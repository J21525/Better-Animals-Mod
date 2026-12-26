@echo off
cd /d "%~dp0.."
set MOD=../BetterAnimalsMod
bin\x64\Tools-x64.exe /build farmAnimalsResources.rsc /pathres %MOD% /pathdat %MOD%/bin
if "%1"=="package" (
    bin\x64\Tools-x64.exe /mod Package.rsc:farmAnimals /pathres %MOD% /pathdat %MOD%/bin
) else (
    bin\x64\Application-x64-profile.exe /ref farmAnimalsResources.rsc /pathres %MOD% /pathdat %MOD%/bin
)
pause