# Keji-agent (Hermes Knowledge Gateway) macOS Port Goal

## Objective
Transform the Hermes Knowledge Gateway (referred to as Keji-agent) project into a macOS natively runnable version.

## Priority Order
1. **P0**: macOS can run the Web service natively
2. **P1**: Preserve all Windows original capabilities
3. **P2**: Maximize Mac compatibility
4. **P3**: Safe degradation with clear messaging for incompatible features

## Key Requirements
- Keep all Windows .bat/.ps1 scripts (none exist yet, but preserve if added)
- Add macOS dependency files
- Add macOS startup scripts
- Add macOS check scripts
- Fix any Windows-only imports that would crash macOS startup
- Windows-only features must safely degrade on macOS
- macOS must at least start Web service
- macOS browser can access homepage
- macOS /health returns ok
- Missing API Key must not crash service startup
- Complete documentation and verified acceptance results

## Phases
0. Initialize external memory files
1. Audit requirements.txt and codebase
2. Split dependencies
3. Create platform compatibility layer
4. Create macOS scripts
5. Fix startup chain
6. Create final verification script
7. Documentation
8. Final verification
