# language: pt
# F08 — Interface responsiva (RN01, RN02, RN03, RN14, RN16, RN18)

Funcionalidade: Interface responsiva para celular e computador

  Contexto:
    Dado que existem objetos cadastrados e validados no sistema:
      | descricao              | local      | data       | status     |
      | Garrafa térmica azul   | Biblioteca | 05/10/2026 | DISPONIVEL |
      | Caderno de Informática | Sala 04    | 06/10/2026 | DISPONIVEL |
      | Carregador USB-C       | Refeitório | 01/10/2026 | RETIRADO   |

  Cenário: Tela de entrada em celular (RN01, RN18)
    Dado que a janela do navegador tem largura "390" e altura "844"
    Quando alguém abre a tela de entrada
    Então a folha de estilos responsiva é aplicada
    E o conteúdo da tela não tem rolagem horizontal
    E os campos "Matrícula" e "Senha" e o botão "Entrar" estão visíveis
    E os campos de acesso usam teclado de texto no celular

  Cenário: Consulta em celular preserva regras de perfil (RN02, RN03, RN18)
    Dado que a janela do navegador tem largura "390" e altura "844"
    E que um usuário entrou no sistema
    Quando ele acessa a consulta de achados e perdidos
    Então a barra de navegação superior mostra o nome do sistema e o perfil ativo
    E a busca e a lista de itens estão visíveis sem rolagem horizontal
    E ele não vê controle de filtro por situação
    E ele não vê o rótulo "Local:" na lista

  Cenário: Para computador na consulta sem trocar de sessão (RN18)
    Dado que a janela do navegador tem largura "390" e altura "844"
    E que um usuário entrou no sistema
    Quando ele acessa a consulta de achados e perdidos
    Então a lista de itens usa uma coluna no celular
    Quando a janela passa a ter largura "1280" e altura "800"
    Então a lista de itens usa duas colunas no computador
    Quando a janela passa a ter largura "390" e altura "844"
    Então a lista de itens usa uma coluna no celular

  Cenário: Contraste visual no celular e no computador (RN18)
    Dado que a janela do navegador tem largura "390" e altura "844"
    E que um servidor do SADI entrou no sistema
    Quando ele acessa a consulta de achados e perdidos
    Então o fundo, os cartões, os campos e os botões têm contornos visíveis
    Quando a janela passa a ter largura "1280" e altura "800"
    Então o fundo, os cartões, os campos e os botões têm contornos visíveis

  Cenário: Detalhe e ações em computador (RN02, RN03, RN18)
    Dado que a janela do navegador tem largura "1280" e altura "800"
    E que um servidor do SADI entrou no sistema
    Quando ele abre os detalhes do item "Garrafa térmica azul"
    Então a folha de estilos responsiva é aplicada
    E o cartão de detalhe usa layout de computador
    E o botão "Editar objeto" e o botão "Voltar" estão visíveis
    E ele vê o rótulo "Descrição" no detalhe

  Cenário: Blocos de ações do detalhe no celular e no computador (RN03, RN18)
    Dado que a janela do navegador tem largura "390" e altura "844"
    E que um servidor do SADI entrou no sistema
    Quando ele abre os detalhes do item "Garrafa térmica azul"
    Então o conteúdo da tela não tem rolagem horizontal
    E os blocos de ações do detalhe ficam visíveis e separados
    E os botões das ações do detalhe mantêm largura moderada
    Quando a janela passa a ter largura "1280" e altura "800"
    Então o conteúdo da tela não tem rolagem horizontal
    E os blocos de ações do detalhe ficam visíveis e separados
    E os botões das ações do detalhe mantêm largura moderada

  Cenário: Histórico em computador continua somente leitura (RN14, RN16, RN18)
    Dado que a janela do navegador tem largura "1280" e altura "800"
    E historico_alteracao registra para "Garrafa térmica azul" o campo "descricao", o valor anterior "Garrafa azul", o valor novo "Garrafa térmica azul", o usuário "1987654" e a data/hora "2026-10-06T12:00:00Z"
    E que um servidor do SADI entrou no sistema
    Quando ele força o endereço da tela "Consultar histórico"
    Então a busca do histórico e a tabela ficam visíveis
    E a tela "Consultar histórico" não oferece ações de editar, apagar ou salvar dados

  Cenário: Registros pendentes em computador mantêm as duas ações juntas (RN03, RN18)
    Dado que a janela do navegador tem largura "1280" e altura "800"
    E que existe um objeto com situação "PENDENTE_CONFIRMACAO"
    E que um servidor do SADI entrou no sistema
    Quando ele navega pelos botões da tela Início até a tela "Registros pendentes", sem abrir endereço direto
    Então os botões "Confirmar registro" e "Recusar registro" ficam alinhados no cartão
