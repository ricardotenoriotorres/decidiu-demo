# DeciDIU · Reposição de insumos

Compare os saldos de unidades fictícias e veja onde a reposição é mais urgente.

Demonstração independente de portfólio de [Ricardo Tenório Torres](https://www.linkedin.com/in/ricardotenoriotorres/). O código foi escrito com auxílio de IA para ilustrar um fluxo do projeto. A aplicação usa somente dados inventados e roda localmente, sem conexão com sistemas institucionais.

## Acessos fictícios

| Perfil | Usuário | Senha | Permissões |
|---|---|---|---|
| Gestão | `gestao` | `EstoqueDemo!26` | Consultar, exportar e editar |
| Consulta | `consulta` | `VerDemo!26` | Consultar e exportar |

As credenciais são públicas e exclusivas da demonstração. Use apenas localmente e não insira dados reais.

## Como executar

Na pasta do projeto, com Python 3.12 e um ambiente virtual ativo, execute

```sh
python -m pip install -r requirements.txt
python app.py
```

Abra [a tela de entrada](http://127.0.0.1:5052/login) no mesmo computador. Para executar os testes, use `python -m unittest -v`.

## Experimento

O painel calcula a diferença entre o mínimo e o saldo de cada item. Se houver sobra, a reposição é zero. Teste mudar o saldo de material educativo da Unidade Jasmim de 25 para 60. A necessidade de reposição cai de 35 para zero. Não há cadastros clínicos ou de pacientes.

Filtre por Unidade e baixe o CSV. Ao sair, os valores iniciais são restaurados. A conta de consulta não tem permissão para alterar os registros.

## Implementação

Flask renderiza a interface em português com Jinja. O SQLite em memória calcula os indicadores por consulta parametrizada. Cada sessão mantém seus ajustes em um cookie assinado. A aplicação valida permissões e limites no servidor e verifica um token CSRF nas operações de escrita.
