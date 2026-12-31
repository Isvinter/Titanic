#include "ImportMeshesCommandlet.h"
#include "AssetCompilingManager.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "Engine/StaticMesh.h"
#include "HAL/FileManager.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/SecureHash.h"
#include "PhysicsEngine/BodySetup.h"
#include "Serialization/MemoryReader.h"
#include "StaticMeshAttributes.h"
#include "UObject/MetaData.h"
#include "UObject/Package.h"
#include "UObject/SavePackage.h"

DEFINE_LOG_CATEGORY_STATIC(LogTitanicImport, Log, All);
static const TCHAR* GImporterVersion = TEXT("3");

/** File: "TMSH", flags (1 nanite, 2 simple convex collision, 4 no collision), nMat {len,utf8}, nVert, float3[], nTri, int3[], normal float3[3n], uv float2[3n], mat int[n]. Centimetres, UE axes. */
static UStaticMesh* ImportOne(const FString& File, const FString& Dir)
{
	TArray<uint8> Bytes;
	if (!FFileHelper::LoadFileToArray(Bytes, *File)) return nullptr;
	const FString Hash = FMD5::HashBytes(Bytes.GetData(), Bytes.Num()) + GImporterVersion;
	const FString Name = TEXT("SM_") + FPaths::GetBaseFilename(File), Path = Dir / Name;
	if (FPackageName::DoesPackageExist(Path))
		if (UStaticMesh* Old = LoadObject<UStaticMesh>(nullptr, *(Path + TEXT(".") + Name)))
			if (Old->GetPackage()->GetMetaData().GetValue(Old, TEXT("SrcHash")) == Hash) return nullptr;

	FMemoryReader R(Bytes);
	uint32 Magic = 0; int32 Flags = 0, NMat = 0, NVert = 0, NTri = 0;
	R << Magic << Flags << NMat;
	if (Magic != 0x48534d54) { UE_LOG(LogTitanicImport, Error, TEXT("%s: bad magic"), *File); return nullptr; }
	TArray<FString> Mats;
	for (int32 i = 0; i < NMat; ++i)
	{
		int32 Len = 0; R << Len; TArray<ANSICHAR> S; S.SetNumZeroed(Len + 1); R.Serialize(S.GetData(), Len); Mats.Add(ANSI_TO_TCHAR(S.GetData()));
	}
	auto Block = [&R]<typename T>(TArray<T>& A, int32 N) { A.SetNumUninitialized(N); R.Serialize(A.GetData(), int64(N) * sizeof(T)); };
	TArray<FVector3f> Pos, Nrm; TArray<FIntVector> Tri; TArray<FVector2f> UV; TArray<int32> Mat;
	R << NVert; Block(Pos, NVert); R << NTri; Block(Tri, NTri); Block(Nrm, NTri * 3); Block(UV, NTri * 3); Block(Mat, NTri);
	TArray<FBox3f> Boxes; TArray<FVector3f> HullPts; if (Flags & 8) { int32 NB = 0, NH = 0; R << NB << NH; for (int32 i = 0; i < NB; ++i) { FVector3f a, b; R << a << b; Boxes.Add(FBox3f(a, b)); } Block(HullPts, NH); }
	if (R.IsError()) { UE_LOG(LogTitanicImport, Error, TEXT("%s: truncated"), *File); return nullptr; }

	UPackage* Pkg = CreatePackage(*Path); Pkg->FullyLoad();
	UStaticMesh* Mesh = FindObject<UStaticMesh>(Pkg, *Name);
	const bool bNew = !Mesh;
	if (bNew) Mesh = NewObject<UStaticMesh>(Pkg, *Name, RF_Public | RF_Standalone);
	Mesh->GetStaticMaterials().Reset();
	for (const FString& M : Mats)
	{
		UMaterialInterface* MI = LoadObject<UMaterialInterface>(nullptr, *FString::Printf(TEXT("/Game/Mat/MI_%s.MI_%s"), *M, *M), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!MI) UE_LOG(LogTitanicImport, Warning, TEXT("%s: no material %s"), *Name, *M);
		Mesh->GetStaticMaterials().Add(FStaticMaterial(MI, *M, *M));
	}
	FMeshDescription D; FStaticMeshAttributes At(D); At.Register();
	D.ReserveNewVertices(NVert); D.ReserveNewVertexInstances(NTri * 3); D.ReserveNewTriangles(NTri); D.ReserveNewEdges(NTri * 2);
	auto VP = At.GetVertexPositions(); auto VN = At.GetVertexInstanceNormals(); auto VU = At.GetVertexInstanceUVs(); auto GN = At.GetPolygonGroupMaterialSlotNames(); auto VC = At.GetVertexInstanceColors();
	TArray<FVertexID> V; V.SetNum(NVert); TArray<FPolygonGroupID> G;
	for (int32 i = 0; i < NVert; ++i) { V[i] = D.CreateVertex(); VP[V[i]] = Pos[i]; }
	for (const FString& M : Mats) { G.Add(D.CreatePolygonGroup()); GN[G.Last()] = *M; }
	for (int32 t = 0; t < NTri; ++t)
	{
		FVertexInstanceID I[3];
		for (int32 k = 0; k < 3; ++k)
		{
			I[k] = D.CreateVertexInstance(V[Tri[t][k]]); VN[I[k]] = Nrm[t * 3 + k]; VU.Set(I[k], 0, UV[t * 3 + k]); VC[I[k]] = FVector4f(1, 1, 1, 1);
		}
		D.CreateTriangle(G[Mat[t]], { I[0], I[1], I[2] });
	}
	Mesh->SetNumSourceModels(1);
	FMeshBuildSettings& B = Mesh->GetSourceModel(0).BuildSettings;
	B.bRecomputeNormals = false; B.bRecomputeTangents = true; B.bUseMikkTSpace = false; B.bGenerateLightmapUVs = false; B.bRemoveDegenerates = true; B.bUseFullPrecisionUVs = true;
	FMeshNaniteSettings N = Mesh->GetNaniteSettings();
	N.bEnabled = (Flags & 1) != 0; N.FallbackTarget = ENaniteFallbackTarget::PercentTriangles; N.FallbackPercentTriangles = NTri > 200000 ? .25f : 1.f;
	Mesh->SetNaniteSettings(N);
	Mesh->CreateMeshDescription(0, MoveTemp(D)); Mesh->CommitMeshDescription(0);
	Mesh->SetImportVersion(EImportStaticMeshVersion::LastVersion);
	Mesh->CreateBodySetup();
	UBodySetup* BS = Mesh->GetBodySetup();
	BS->AggGeom.EmptyElements(); BS->DefaultInstance.SetCollisionProfileName(Flags & 4 ? TEXT("NoCollision") : TEXT("BlockAll"));
	if (Flags & 8)
	{
		for (const FBox3f& Bx : Boxes) { FKBoxElem E; E.Center = FVector(Bx.GetCenter()); const FVector3f S = Bx.GetSize(); E.X = S.X; E.Y = S.Y; E.Z = S.Z; BS->AggGeom.BoxElems.Add(E); }
		if (HullPts.Num() > 3) { FKConvexElem C; for (const FVector3f& P : HullPts) C.VertexData.Add(FVector(P)); C.UpdateElemBox(); BS->AggGeom.ConvexElems.Add(C); }
		BS->CollisionTraceFlag = Flags & 2 ? CTF_UseDefault : CTF_UseSimpleAsComplex;
	}
	else if (Flags & 2)
	{
		FKConvexElem C; C.VertexData.Reserve(NVert);
		for (const FVector3f& P : Pos) C.VertexData.Add(FVector(P));
		if (NVert > 64) { const FBox3f Bx(Pos); FKBoxElem E; E.Center = FVector(Bx.GetCenter()); const FVector3f S = Bx.GetSize(); E.X = S.X; E.Y = S.Y; E.Z = S.Z; BS->AggGeom.BoxElems.Add(E); }
		else { C.UpdateElemBox(); BS->AggGeom.ConvexElems.Add(C); }
		BS->CollisionTraceFlag = CTF_UseDefault;
	}
	else BS->CollisionTraceFlag = CTF_UseComplexAsSimple;
	BS->InvalidatePhysicsData();
	TArray<FText> Errors; Mesh->Build(true, &Errors);
	for (const FText& E : Errors) UE_LOG(LogTitanicImport, Warning, TEXT("%s: %s"), *Name, *E.ToString());
	Pkg->GetMetaData().SetValue(Mesh, TEXT("SrcHash"), *Hash);
	Mesh->PostEditChange(); Mesh->MarkPackageDirty();
	if (bNew) FAssetRegistryModule::AssetCreated(Mesh);
	FSavePackageArgs Args; Args.TopLevelFlags = RF_Public | RF_Standalone;
	if (!UPackage::SavePackage(Pkg, Mesh, *FPackageName::LongPackageNameToFilename(Path, FPackageName::GetAssetPackageExtension()), Args)) UE_LOG(LogTitanicImport, Error, TEXT("%s: save failed"), *Name);
	return Mesh;
}

int32 UImportMeshesCommandlet::Main(const FString& Params)
{
	FString Src; FParse::Value(*Params, TEXT("src="), Src);
	FString Dst = TEXT("/Game/Gen"); FParse::Value(*Params, TEXT("dst="), Dst);
	TArray<FString> Files; IFileManager::Get().FindFiles(Files, *(Src / TEXT("*.tmesh")), true, false); Files.Sort();
	int32 Done = 0;
	for (const FString& F : Files)
	{
		if (ImportOne(Src / F, Dst)) { ++Done; if (Done % 40 == 0) CollectGarbage(GARBAGE_COLLECTION_KEEPFLAGS); }
	}
	UE_LOG(LogTitanicImport, Display, TEXT("IMPORTED %d of %d meshes"), Done, Files.Num());
	FAssetCompilingManager::Get().FinishAllCompilation(); GLog->Flush();
	FPlatformMisc::RequestExitWithStatus(true, Files.Num() ? 0 : 1);      // skip engine teardown, which crashes with meshes still referenced
	return 0;
}
