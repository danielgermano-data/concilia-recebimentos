*** Settings ***
Documentation    Gera a fila de conferência do lote de recebimentos para a equipe responsável.
Library          planilha.py

*** Variables ***
${LOTE}     ${CURDIR}/../dados/lote.json
${SAIDA}    ${OUTPUT DIR}/pendencias.xlsx

*** Tasks ***
Gerar planilha de conferência
    ${total}=    Exportar pendencias    ${LOTE}    ${SAIDA}
    Log To Console    Linhas para conferência: ${total}
