# Acompanhamento de requisitos não funcionais (Sprint 1)

[English](nfr-tracking.en.md)

Exigido pelo enunciado (relatório, ponto 6: lista de requisitos não funcionais e breve descrição de como foram resolvidos). Os RNF são os do SRS entregue ([Secção 7, Atributos de qualidade](../srs/latex/amaply-srs.tex)), complementados pelos comentários dos stakeholders recebidos sobre o mesmo (**comentários ainda não recolhidos no repositório: acrescentar aqui quando existirem**). O enunciado acrescenta duas restrições explícitas.

**A seleção de RNF abaixo é um rascunho por relevância para as histórias do Sprint 1; a equipa tem de a confirmar e justificar qualquer exclusão.**

| ID | Requisito (resumo) | Prioridade no SRS | Relevante para | Como é cumprido | Estado |
|---|---|---|---|---|---|
| Enunciado | Princípios de design REST | Enunciado 1.4 | Todas as histórias | A definir | Por fazer |
| Enunciado | Tecnologias de livre acesso | Enunciado 1.4 | Stack | A definir | Por fazer |
| NFR-U-01 | Utilizador de primeira vez conclui a tarefa principal em menos de 3 minutos | Should | S1-US4, S1-US6 | A definir | Por fazer |
| NFR-U-03 | Tarefas principais utilizáveis em smartphone de 360 px | Must | Todas as interfaces | A definir | Por fazer |
| NFR-P-01 | 95% das ações respondem em menos de 2 segundos | Should | Todas | A definir | Por fazer |
| NFR-P-03 | Notificações enviadas até 5 minutos após o evento | Should | S1-US2 | A definir | Por fazer |
| NFR-S-03 | Palavras-passe guardadas com hash adaptativo forte | Should | Habilitador | A definir | Por fazer |
| NFR-S-04 | Acesso por papéis | Must | Todas | A definir | Por fazer |
| NFR-S-05 | Registo de auditoria imutável das operações financeiras | Must | S1-US5 | A definir | Por fazer |
| NFR-O-02 | Variantes de regras da AMAP configuráveis sem alterar código | Must | S1-US2, S1-US3 | A definir | Por fazer |
| NFR-O-03 | Multi-tenant por AMAP | Should | Habilitador | A definir | Por fazer |

Exemplo do nível de detalhe esperado (do enunciado): "Para garantir o funcionamento sem ligação à internet foi (...). Quando a aplicação retomava o acesso foi realizado (...) para garantir o sincronismo com o backend." Escrever cada entrada deste modo depois de implementada.
