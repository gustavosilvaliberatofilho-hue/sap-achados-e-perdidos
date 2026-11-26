# Proposta: F03 — Registrar Objeto Encontrado

## Por quê
Sem um registro padronizado no momento em que um item é encontrado no campus, as informações ficam dispersas e dificultam a devolução ao dono[cite: 4, 6].

## O que muda
- Adiciona a capacidade `registro-objeto` para cadastrar objetos encontrados com descrição, local escolhido entre os locais cadastrados, data e foto obrigatória (RN04, RN10).
- Apresenta a descrição curta como "Nome do Objeto" no formulário de registro, com limite de 150 caracteres visível e validado no servidor, reaproveitando a coluna `descricao` (RN04, RN08, RN15, RN18).
- A COMUNIDADE registra com situação `PENDENTE_CONFIRMACAO`; o `ADMIN_SADI` registra já como `DISPONIVEL`, com `id_usuario_validador` preenchido (RN03, RN05, RN10).
- Acrescenta a tela "Registros pendentes" e o botão "Confirmar registro", exclusivos do `ADMIN_SADI`, com a mudança registrada em `historico_alteracao` (RN03, RN05, RN16).
- Referências: `F03`, `RN03`, `RN04`, `RN05`, `RN10`, `RN16` e `tests/e2e/features/F03-registrar-objeto.feature`[cite: 9, 10].

## Fora de escopo
- Envio automático de notificações por WhatsApp, SMS ou e-mail após o cadastro[cite: 8].
