@echo off
rem Put the AnimalsMod folder inside the Banished kit folder.
rem Usage: build.bat          (compile and run)
rem        build.bat package  (create farmAnimals.pkm)
cd /d "%~dp0.."
bin\x64\Tools-x64.exe /build farmAnimalsResources.rsc /pathres ../AnimalsMod /pathdat ../AnimalsMod/bin
if "%1"=="package" (
    bin\x64\Tools-x64.exe /mod Package.rsc:farmAnimals /pathres ../AnimalsMod /pathdat ../AnimalsMod/bin
) else (
    bin\x64\Application-x64-profile.exe /ref farmAnimalsResources.rsc /pathres ../AnimalsMod /pathdat ../AnimalsMod/bin
)
