# Conciliação de recebimentos

Um pedido de 100 unidades chega em duas entregas. O registro da segunda entrega é reenviado. O conferente precisa saber quanto entrou e quais linhas exigem contagem física. Este programa compara o pedido, a nota e os recebimentos e emite um relatório JSON por linha.

## Teste com dados públicos

No processo 177/2024 do CRCMG, a ordem 12462 pede **duas caixas de 50 canetas**, a nota fiscal registra **100 unidades** e o atesto confirma o recebimento das duas caixas. O conciliador fechou a linha com saldo zero. Reenviar o atesto em teste manteve o total em 100. [Pedido, atesto e nota no processo oficial](https://crcmg.org.br/wp-content/uploads/2024/11/PROCESSO-COMPLETO-8.pdf#page=15)

O verificador lê o PDF por página, obtém o fator de conversão do próprio pedido e envia à função `conciliar` os três eventos em unidades de caneta. O pedido está na página 15, o atesto na 16 e a nota na 17. A repetição do atesto foi introduzida na execução para testar duplicidade. [Resultado da execução](validacao/resultado.json) · [Verificação no GitHub Actions](https://github.com/danielgermano-data/concilia-recebimentos/actions/workflows/dados-publicos.yml)

<details>
<summary>Reproduzir com Python 3.12</summary>

Instale as dependências com `python -m pip install pypdf==6.14.2`. Na raiz do repositório, execute `python validacao/executar.py`.

</details>

## Executar com Python 3.11+

~~~sh
python conciliar.py
python conciliar.py dados/lote.json
python -m unittest -v
~~~

O exemplo fictício contém uma linha conciliada, uma entrega parcial com divergência no faturamento e uma entrega sem pedido. Cada evento identifica uma linha de documento com tipo e id. A chave linha vincula os três documentos ao mesmo item do pedido. Quantidades são inteiras positivas na mesma unidade. Saldo negativo indica recebimento acima da quantidade faturada.

O processamento aceita eventos fora de ordem e deduplica por tipo e id dentro do lote. Reutilizar um id com dados diferentes rejeita o lote inteiro com código de saída 2. A saída é uma projeção recalculável do histórico informado. Persistência em ERP, devoluções, valores fiscais e conversão de unidades estão fora do escopo desta versão.

## Resultado reproduzido

### Automação da conferência em Excel

A tarefa do Robot Framework lê o lote, chama o conciliador e entrega uma planilha com as linhas que precisam de conferência física. No exemplo, P1/2 fica com saldo de 2 e P2/1 com saldo de -1. A linha já conciliada fica fora da fila. Ao rejeitar um novo lote, a tarefa conserva a última planilha válida. O fluxo de portfólio foi criado com assistência de IA.

~~~sh
python -m pip install -r automacao/requirements.txt
python -m robot -d resultado automacao/conferencia.robot
python automacao/verificar.py
~~~

O arquivo gerado fica em `resultado/pendencias.xlsx`. Use `--variable LOTE:caminho.json` antes do arquivo .robot para processar outro lote.

### Consultar um lote processado

O utilitário C# grava um documento por lote em LiteDB, um banco NoSQL local. Ele recebe a saída do conciliador. O conferente pode consultar as pendências mais tarde sem precisar do arquivo de entrada. Reprocessar o mesmo lote substitui seu documento em uma única operação, depois da validação. A consulta abre o banco em modo de leitura.

~~~sh
dotnet build historico/Historico.csproj -c Release
python conciliar.py | dotnet historico/bin/Release/net8.0/Historico.dll guardar exemplo.db lote-1
dotnet historico/bin/Release/net8.0/Historico.dll consultar exemplo.db lote-1
python historico/verificar.py
~~~

O lote de demonstração fecha a primeira linha em 100 unidades mesmo com uma repetição. A segunda linha tem saldo de duas unidades a receber em relação à nota. A terceira requer investigação por ausência de pedido e nota.

## Entrega acima do faturado

No teste com 100 unidades faturadas e duas entregas de 70 e 36, o relatório registrou 106 unidades recebidas e saldo de −6. Reenviar o segundo evento manteve o mesmo total e a linha em revisão. Uma entrada como `[null]` agora rejeita o lote com código 2 e uma mensagem sobre o formato do evento.
