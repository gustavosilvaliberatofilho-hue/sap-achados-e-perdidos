# Referência visual consolidada — Figma "Achados e perdidos - IFMA"

## Origem e uso

Este documento consolida a direção visual dos PDFs do Figma **"Achados e
perdidos - IFMA"** enviados na conversa. Os PDFs não estão salvos no repositório;
por isso, aqui ficam registradas apenas as decisões visuais comunicadas e a
correspondência com as telas atuais do sistema. Se os arquivos forem
disponibilizados depois, devem ser guardados em `docs/` e referenciados neste
documento.

A referência serve de apoio para a change
`openspec/changes/design-responsivo-figma/`. Ela complementa — nunca substitui —
`docs/03-interface.md`, `docs/01-escopo-e-regras.md` e os testes em
`tests/e2e/features/`.

Elementos decorativos de mockup de celular, como a barra de hora "9:41", o
teclado desenhado, a moldura do aparelho e outros artefatos de apresentação,
**não fazem parte da interface** e não devem ser reproduzidos.

## Identidade visual

- Nome do produto: **Achados e perdidos - IFMA**.
- Paleta: verde institucional do IFMA como cor principal, fundo verde bem claro
  e branco para cartões e superfícies de leitura.
- Contornos reforçados em campos, cartões, tabelas, distintivos e opções; azul
  para foco, ações secundárias e hover de lista; vermelho para risco e erros.
- Cartões com cantos arredondados, sombra leve e espaçamento generoso.
- Tipografia limpa, com hierarquia clara entre título da tela, título de cartão,
  texto de apoio e rótulos de campos.
- Ação principal sempre evidente; ações secundárias com menos destaque.
- Situação do item sempre acompanhada de texto, nunca apenas de cor.
- A mesma identidade visual aparece no celular e no computador; o desktop é uma
  reorganização do conteúdo, não um tema diferente.

### Tokens visuais

Os nomes abaixo descrevem papéis de cor e forma. Os valores exatos (códigos de
cor e família tipográfica) devem ser conferidos nos PDFs originais quando
estiverem disponíveis; este documento não inventa valores numéricos.

| Token | Uso | Aplicação |
| --- | --- | --- |
| `verde-ifma` | Cor institucional: ação principal, barra superior, destaques | Botão "Entrar", links ativos, cabeçalhos |
| `verde-ifma-escuro` | Texto sobre fundo claro e hover/foco | Títulos, rótulos, navegação |
| `fundo-claro` | Fundo das páginas | Corpo da página, atrás dos cartões |
| `superficie` | Superfície de leitura | Cartões, tabelas, formulários |
| `borda-suave` | Delimitação legível | Bordas de cartões, campos e tabelas |
| `azul-acento` | Foco, ações secundárias e opções ativas | Contorno de "Voltar", foco de campos, hover da lista |
| `vermelho-alerta` | Risco e erro com texto explícito | "Recusar registro", mensagens de erro |
| `texto-principal` | Conteúdo principal | Descrição do objeto, valores |
| `texto-secundario` | Informação de apoio | Data, rótulos, ajuda |
| `situacao-*` | Estado do item com texto complementar | "Disponível", "Solicitado", "Retirado", "Pendente de confirmação", "Recusado" |

### Componentes

- **Cartão**: cantos arredondados, título curto, conteúdo em coluna no celular e
  agrupado em grade no computador.
- **Botão**: ação principal preenchida em verde; ações secundárias em contorno;
  ações de risco (por exemplo, "Recusar registro") com contorno de alerta e
  texto explícito.
- **Campo**: rótulo visível acima do campo, altura confortável ao toque e erro
  apresentado perto do campo.
- **Distintivo de situação**: cor mais o texto exato da situação; alertas de
  "Solicitado há X dias" e "Prazo de 14 dias vencido" sempre por escrito.
- **Navegação superior**: no desktop, barra no topo com nome do sistema, perfil
  ativo e saída; no celular, o conteúdo vem primeiro e a navegação fica
  compacta.
- **Imagem do objeto**: moldura arredondada, proporção preservada e texto
  alternativo; nunca substitui o rótulo "Nome do Objeto".
- **Tabelarolável**: em telas de histórico, a tabela pode rolar na horizontal
  quando a largura for pequena, sem esconder os cabeçalhos.

## Telas e correspondência com o sistema

| Tela do Figma | Tela/rota atual | Celular (até 768px) | Computador (acima de 768px) |
| --- | --- | --- | --- |
| Login | `login` → `/` (`autenticacao/login.html`) | Cartão único centralizado, campos "Matrícula" e "Senha" empilhados, botão "Entrar" largo | Cartão centralizado em coluna mais estreita, com o mesmo verde institucional e fundo claro |
| Seleção de perfil | `inicio` → `/inicio/` (`autenticacao/inicio.html`, `#perfil-usuario`) | Cartões empilhados para "Administrador do SADI" e "Membro da Comunidade" como identificação do perfil ativo | Cartões lado a lado; o perfil ativo é destacado, sem permitir troca de perfil |
| Home da comunidade | `inicio` → `/inicio/` | Botões grandes em coluna: "Consultar itens", "Registrar objeto", "Sair" | Botões em grade, com "Consultar itens" como ação principal |
| Busca/consulta | `consulta_itens` → `/consulta/` (`consulta/consulta_itens.html`) | Busca, filtro (quando permitido) e lista em coluna única; texto "Nenhum item encontrado." quando vazia | Busca e filtro na mesma linha; cards de itens em duas ou mais colunas |
| Detalhe do item | `detalhe_item` → `/itens/<id>/` (`consulta/detalhe_item.html`) | Foto, "Nome do Objeto", data e situação em coluna; ações separadas nos blocos "Fluxo do item", "Ações do objeto" e "Navegação" | Foto em uma coluna e informações/ações em outra; "Nova situação" com "Alterar situação" na mesma linha, ações do objeto e navegação em grade curta; rótulo "Descrição" e "Local encontrado" apenas para `ADMIN_SADI` (RN08) |
| Painel SADI | `inicio` → `/inicio/` com `#botao-registros-pendentes` e `#botao-consultar-historico` | Indicadores e atalhos empilhados | Indicadores em grade e atalhos lado a lado, mantendo a ordem dos botões |
| Gerenciar itens | `registros_pendentes` → `/registros-pendentes/` e `consulta_historico_geral` → `/consultar-historico/` | Um cartão por registro; botões "Confirmar registro" e "Recusar registro" no mesmo cartão; histórico em tabela rolável | Cartões em grade; tabelas com colunas legíveis e cabeçalhos claros |
| Registrar item | `registrar_objeto` → `/registrar-objeto/` (`registro/novo_registro.html`) | Campos "Nome do Objeto", "Local", "Data", "Foto do objeto" em coluna; botão "Registrar objeto" no fim | Formulário em duas colunas: dados textuais à esquerda, foto e ajuda à direita |
| Agendamento | Fluxo de devolução: `formulario_devolucao`, `confirmar_devolucao`, `devolucao_concluida` (`devolucao/*.html`) | Etapas em coluna: item, "Matrícula da pessoa responsável pela retirada", aviso e confirmação | Item e resumo em uma coluna; matrícula, aviso e confirmação em outra |
| Editar objeto (F07) | `editar_objeto` → `/itens/<id>/editar/` (`registro/editar_objeto.html`) | Formulário em coluna; local apenas informado, sem campo editável | Formulário em duas colunas; `#local-atual` permanece somente leitura (RN15) |
| Histórico do item (F06) | `historico_item` → `/itens/<id>/historico/` (`consulta/historico_item.html`) | Blocos "Retiradas" e "Alterações" empilhados, tabelas roláveis | Blocos lado a lado; colunas "Retiradas" e "Alterações" legíveis sem rolagem horizontal |

**Nota sobre o Figma:** as telas "seleção de perfil" e "agendamento" são usadas
aqui apenas como referência de layout. O sistema não possui rota para trocar de
perfil nem para agendar retirada; a implementação deve aplicar a linguagem
visual dessas telas ao perfil ativo e ao fluxo de devolução existente, sem criar
rotas, estados ou regras novas.

## Comportamento mobile e computador

- **Celular (largura até 768px):** coluna única, cartões compactos, botões com
  área de toque ampla e sem rolagem horizontal da página. É o layout de
  referência do Figma.
- **Computador (largura acima de 768px):** barra de navegação superior, container
  largo responsivo, cards e indicadores em grade com colunas, detalhes e
  formulários organizados em colunas e tabelas com cabeçalhos fixos.
- **"Para computador" no navegador do celular:** o sistema deve reagir à largura
  efetiva da janela. Quando o navegador passa a renderizar acima de 768px, a
  interface assumes o layout de computador com a mesma identidade visual; quando
  volta à largura de celular, volta ao layout compacto. Não é necessário detectar
  o tipo de aparelho.
- Nenhuma informação ou ação pode aparecer ou desaparecer por causa do tamanho da
  tela: apenas a disposição muda. Visibilidade continua determinada pelo perfil
  (RN02, RN03).

## Compatibilidade com F01–F07

A mudança é somente de apresentação. Devem permanecer intactos:

- Rotas, nomes de rotas e parâmetros usados pelos testes (`/`, `/inicio/`,
  `/consulta/`, `/itens/<id>/`, `/registrar-objeto/`, `/registros-pendentes/`,
  `/consultar-historico/`, rotas de devolução, situação e edição).
- Identificadores e nomes de campos cobrados pelos testes, entre eles
  `#matricula`, `#senha`, `#perfil-usuario`, `#botoes-inicio`, `#q`, `#situacao`,
  `#descricao`, `#id_local`, `#data_encontrado`, `#foto`, `#situacao-nova`,
  `#botao-alterar-situacao`, `#botao-confirmar-registro`,
  `#botao-recusar-registro`, `#matricula` (devolução), `#confirmar-devolucao`,
  `#campo-pesquisa-historico`, `#bloco-retiradas`, `#bloco-alteracoes`,
  `#observacoes` e `#botao-salvar-alteracoes`.
- Estruturas consultadas diretamente nos testes: `#botoes-inicio > a`,
  `a.list-group-item`, `article.card`, linhas e células das tabelas de histórico,
  formulários `method="get"` na consulta de histórico e ausência de formulário
  `method="post"` nas telas somente leitura.
- Textos exatos dos testes, incluindo "Nome do Objeto", "Descrição",
  "Até 150 caracteres.", "Detalhes opcionais visíveis apenas para o SADI.",
  "Busca por descrição", "Busca por descrição ou local",
  "Local encontrado", "Nenhum item encontrado.", "Registrar objeto",
  "Confirmar registro", "Recusar registro", "Registrar devolução",
  "Alterar situação", "Ver histórico", "Salvar alterações" e todas as mensagens
  de erro e sucesso.
- Permissões e visibilidade: no cadastro, comunidade e `ADMIN_SADI` preenchem o
  campo "Descrição"; depois do cadastro, a comunidade vê apenas itens
  "Disponível", sem local, sem "Descrição" e sem ações do SADI, e o
  `ADMIN_SADI` vê local, observações e ações permitidas. O campo "Descrição" com
  observações detalhadas aparece só para o SADI em consulta, detalhe e histórico
  (RN08, RN17).
- Edição: local cadastrado exibido apenas como informação, sem campo para
  alterá-lo (RN15); situação, validador e histórico preservados.
- Datas e horas apresentadas em `America/Sao_Paulo` (horário de Brasília),
  inclusive histórico e consultas (RN18).
- Histórico somente leitura e imutável (RN14, RN16).

## Acessibilidade

- Rótulos visíveis para todos os campos, foco visível e navegação por teclado.
- Mensagens de erro próximas ao campo e com `role="alert"` quando aplicável.
- Botões e imagens com nome acessível; tabelas com cabeçalhos claros.
- Contraste suficiente entre texto e fundo, sem depender apenas da cor para
  comunicar situação.

## Fora do escopo desta referência

- Novas regras de negócio, novas rotas ou novos campos de formulário.
- Mudança de mensagens, de texto de botões ou de fluxos de autenticação.
- Exibição de histórico, matrículas ou ações do SADI para a comunidade.
- Alteração do contrato do banco de dados (`docs/database-schema.sql`).
- Reprodução de elementos decorativos de mockup de celular.

## Pendências

- Os códigos de cor exatos do verde institucional e a família tipográfica usada
  no Figma não foram transcritos para este documento porque os PDFs não estão
  versionados. Confirmar com os arquivos originais antes de fixar valores.
- Se as telas "seleção de perfil" e "agendamento" do Figma representarem fluxos
  novos (e não apenas linguagem visual), será necessária uma change separada,
  com aprovação das regras e das rotas envolvidas.
