# US7: indicadores de gestão

[English](us7-kpi-contract.en.md)

Responsável: Bendik Halstensen. Implementado em 12 de dezembro de 2026 no ramo `US7`, baseado em `origin/US3` (inclui US1–US6). Sem integração da correção de contas separada. Fórmulas são hipóteses do analista pendentes de validação, não aprovação do cliente.

## Âmbito e rastreabilidade

O [enunciado](../assignment/engreq_tp2_2026_27_sprint1.pdf), secção 1.3 US7, exige valor entregue por produtor/entrega/período e média subscrita por co-produtor/entrega/período. A questão 6.7 do [planeamento](scrum/03_12/planning-meeting-agenda.pt.md) deixa as fórmulas em aberto. É o incremento MVI2 comprometido: usa subscrições/entregas sem bloquear o fluxo principal.

[SRS](../srs/latex/amaply-srs.tex): FR-19 (preços/unidades), FR-24 (compromissos), FR-28 (totais), FR-38 (previsto/real), DR-02–04 (compromisso/real/unidades compatíveis), LOC-03/05/06 (formatos/moedas/unidades), NFR-S-04 (autorização AMAP/papel), NFR-U-03 (360 px). FR-55 trata sustentabilidade e não especifica estes indicadores operacionais/financeiros: o mapeamento anterior é parcial. Não se inventam métricas de sustentabilidade.

## Critérios e fórmulas (`sprint1-v1`)

| Critério | Regra implementada / razão |
|---|---|
| Valor entregue | Somar quantidade real × preço acordado do snapshot imutável US6. Arredondar cada linha half-up a cêntimos com helper US4/US5; depois somar. Nunca usar preço atual do catálogo. |
| Valor subscrito | Somar previsto × preço acordado das alocações US4 ativas, com igual arredondamento. Inclui compromissos futuros do período selecionado. |
| Média por co-produtor | Valor subscrito do grupo dividido pelos IDs distintos com alocações ativas nesse grupo; arredondar half-up. Conta uma pessoa uma vez entre produtos/produtores/datas. Não divide por todos os membros registados. |
| Por entrega | Identidade: data e ponto de recolha no período, separando moeda. Produtor/entrega adiciona produtor. Hipótese por não existir ID de evento de entrega no contrato atual. |
| Por período/produtor | Totais do período, por data/ponto, por produtor no período e por produtor/data/ponto. Mostra valores, denominador e cobertura. |
| Ausência e zero | Sem registo não contribui valor entregue medido e conta como alocação ativa não registada. Zero registado conta como registado. Total zero não prova conclusão de todas as entregas; mostra cobertura. |
| Sem subscrições | Período vazio não tem linhas. Se restam só entregas históricas, mostra valor entregue, denominador zero e média null (não aplicável). |
| Cancelamento/histórico | Valor subscrito só usa alocações ativas; valor entregue preserva histórico mesmo após cancelar origem. Política explícita a validar. |
| Moeda | Grupos separados por moeda; sem conversões nem soma de quantidades incompatíveis. Contrato atual cria EUR; cálculo testa outras moedas separadamente. |
| Permissões/leitura | Só coordenador; período e dados filtrados pela AMAP ativa. Nomes de produtores limitados à AMAP. Não calcula liquidação nem escreve pagamentos/créditos/dados. |
| Apresentação | Inglês/português, formatos regionais, fórmulas/cobertura visíveis, seleção de período, atualização e interface móvel. |

Exemplo: três compromissos de 2,5 kg a EUR 2,35 totalizam EUR 17,64 (três linhas de EUR 5,88). Dois co-produtores distintos dão média EUR 8,82. Entregas reais de 3,125 kg e zero dão EUR 7,34; a terceira mantém-se não registada. Não se infere entrega nem obrigação financeira pela ausência de registo.

São medidas, não regras de faturação US5. Saldos transitados, reembolsos, créditos, liquidações e taxas não entram. Denominador, cancelamento, valorização, identidade de entrega e arredondamento exigem cliente. Usa a fronteira existente `user.amap_id`/papel; revisão de contas pode integrar sem mudar fórmulas.

## API e implementação

`GET /api/kpis?period_id=<id>` exige coordenador. Período obrigatório (422 se ausente); inválido/externo/inexistente: 404 `period_not_found`; dados inválidos: 422 `invalid_kpi_data`; sem login: 401; papel incorreto: 403.

Resposta: `period_id`, `period_name`, `formula_version: "sprint1-v1"` e arrays `summary`, `deliveries`, `producers`, `producer_deliveries`. Exemplo de linha:

```json
{
  "currency": "EUR",
  "subscribed_value": "5.88",
  "delivered_value": "7.34",
  "average_subscribed_value": "5.88",
  "coproducer_count": 1,
  "allocation_count": 1,
  "recorded_count": 1,
  "unrecorded_count": 0
}
```

Entregas adicionam `delivery_date`/`collection_point`; produtores `producer_id`/`producer_name`; combinação inclui ambos. Valores monetários são strings decimais; média indefinida é null. ID de produtor como alternativa se não existir nome autorizado. IDs estáveis/snapshots imutáveis são pré-condições; dados inválidos geram erro, não omissão silenciosa.

Cálculo puro: `app/backend/amaply_api/kpi_calc.py`. Coleções: `subscription_allocations`, `deliveries`; consulta período reutiliza US2. Tipos frontend em `frontend/src/lib/kpis.ts`; página `frontend/src/pages/Kpis.tsx`. Carrega período completo em memória; sem afirmações de desempenho de produção ou paginação.

## Verificação e configuração Atlas

Em 12 de dezembro de 2026 passaram 155 testes backend e build TypeScript/Vite. Testes KPI cobrem cálculos/arredondamento, denominadores distintos, ausência/zero, vazio/histórico, produtores/locais/moedas, dados inválidos, autorização e isolamento AMAP.

Fluxo real Atlas passou em `amaply_bendik_test`: login real → imagem/produto simples/composto US1 → período US2 → snapshot US3 → editar preço catálogo → subscrição US4 → entrega/repetição US6 → indicadores/autorização US7. Preço acordado manteve EUR 2,35 após catálogo mudar para EUR 9,99; subscrito EUR 5,88 e entregue EUR 7,34. US1/US6 não precisaram de alterações específicas para Atlas. Credenciais só no `.env` ignorado, nunca documentadas nem committed.

Browser usou API/login reais Atlas, valores esperados, idiomas e 360 px sem erros de página. Evidência: [desktop EN](screenshots/us7-atlas.en.png), [móvel PT](screenshots/us7-atlas-mobile.pt.png), [diagrama](../../artefacts/sprint1/activity-kpis.pt.mmd). Mostram dados temporários de verificação, não membros reais. Foram removidos só documentos/imagem identificados desta execução; base e índices mantidos. Sem limpar nem semear a base partilhada.

Reprodução deliberada (não recolhida pelo pytest): em `app/backend`, instalar `requirements-dev.txt`, configurar `.env` com base isolada e executar `python tests/atlas_bendik.py`. Adicionar `--browser` com Vite em 5173, Chromium instalado e porta 8000 livre. Script recusa outros nomes de base e limpa fixtures próprias em `finally`. Verificações normais: `python -m pytest -q` no backend e `npm run build` no frontend. Carga, usabilidade com utilizadores representativos, hosting e integração da correção de contas ficam fora desta verificação.
