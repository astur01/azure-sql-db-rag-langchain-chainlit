@echo off
echo ========================================
echo    RAG Application - Test Scripts
echo ========================================
echo.
echo 1. LangGraph (Refactorizado)
echo 2. CrewAI
echo 3. LangChain Simple
echo 4. LangGraph Original
echo 5. Comparar Workflows
echo.
set /p choice="Selecciona una opción (1-5): "

if "%choice%"=="1" (
    echo Iniciando LangGraph...
    chainlit run app-langgraph.py
) else if "%choice%"=="2" (
    echo Iniciando CrewAI...
    chainlit run app-crewai.py
) else if "%choice%"=="3" (
    echo Iniciando LangChain Simple...
    chainlit run app.py
) else if "%choice%"=="4" (
    echo Iniciando LangGraph Original...
    chainlit run app-langgraph-old.py
) else if "%choice%"=="5" (
    echo Comparando Workflows...
    python compare_workflows.py
) else (
    echo Opción inválida
)
pause
