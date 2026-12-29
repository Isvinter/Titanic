#pragma once
#include "Commandlets/Commandlet.h"
#include "ImportMeshesCommandlet.generated.h"
/** -run=TitanicEditor.ImportMeshes -src=<dir>: turns *.tmesh (Tools/meshlib.py) into static mesh assets under /Game/Gen. */
UCLASS()
class UImportMeshesCommandlet : public UCommandlet
{
	GENERATED_BODY()
public:
	virtual int32 Main(const FString& Params) override;
};
