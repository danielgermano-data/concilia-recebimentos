# Conciliação de recebimentos

Um pedido de 100 unidades chega em duas entregas. O registro da segunda entrega é reenviado. O conferente precisa saber quanto entrou e quais linhas exigem contagem física. Este programa compara o pedido, a nota e os recebimentos e emite um relatório JSON por linha.

## Executar com Python 3.11+

~~~sh
python conciliar.py
python conciliar.py dados/lote.json
python -m unittest -v
~~~

O exemplo fictício contém uma linha conciliada, uma entrega parcial com divergência no faturamento e uma entrega sem pedido. Cada evento identifica uma linha de documento com tipo e id. A chave linha vincula os três documentos ao mesmo item do pedido. Quantidades são inteiras positivas na mesma unidade. Saldo negativo indica recebimento acima da quantidade faturada.

O processamento aceita eventos fora de ordem e deduplica por tipo e id dentro do lote. Reutilizar um id com dados diferentes rejeita o lote inteiro com código de saída 2. A saída é uma projeção recalculável do histórico informado. Persistência em ERP, devoluções, valores fiscais e conversão de unidades estão fora do escopo desta versão.

## Resultado reproduzido

O lote de demonstração fecha a primeira linha em 100 unidades mesmo com uma repetição. A segunda linha tem saldo de duas unidades a receber em relação à nota. A terceira requer investigação por ausência de pedido e nota.

## Entrega acima do faturado

No teste com 100 unidades faturadas e duas entregas de 70 e 36, o relatório registrou 106 unidades recebidas e saldo de −6. Reenviar o segundo evento manteve o mesmo total e a linha em revisão. Uma entrada como `[null]` agora rejeita o lote com código 2 e uma mensagem sobre o formato do evento.
