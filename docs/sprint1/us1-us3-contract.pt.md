# Catálogo US1: critérios de aceitação e contrato de integração com US3

[English](us1-us3-contract.en.md)

Data: 7 de dezembro de 2026. Responsável US1: Bendik Halstensen. Consumidora: Joana Rocha (US3).

**Estado: US1 implementada no ramo `US1`; revisão da integração com Joana/cliente pendente.** A secção do contrato implementado prevalece; mantém-se a proposta original pela rastreabilidade e questões de negócio em aberto. Preparada a pedido de Bendik. Autenticação, múltiplos papéis e participação em várias AMAP estão a cargo de outro programador; este contrato não define essa implementação.

## Contrato US1 implementado (7 de dezembro de 2026)

Esta secção prevalece sobre propostas incompatíveis abaixo. Regista implementação no ramo `US1`, não aprovação do cliente nem acordo de Joana. Snapshots e validação de seleções em US3 continuam a cargo de Joana. A secção equivalente inglesa contém o mesmo contrato técnico detalhado.

- Unidades: `kg`, `g`, `l`, `ml`, `unit`, `basket`. Moeda EUR; preço não negativo, até 2 casas decimais/12 algarismos. São escolhas de implementação pendentes de validação. Nome/descrição obrigatórios, Unicode sem espaços nas extremidades, máximo 120/1000 caracteres. Quantidades opcionais, caso indicadas positivas, até 3 casas decimais/12 algarismos. Valores e quantidades serializados como strings decimais.
- Simples sem componentes. Compostos vazios permitidos para cabazes variáveis, ou com referências a simples do mesmo produtor/AMAP. Rejeitam-se compostos aninhados, duplicados e unidades incompatíveis. Componentes continuam selecionáveis individualmente. Sem soma automática dos preços.
- `POST /api/catalogue/images` recebe bytes JPEG/PNG/WebP até 5 MB/20 megapíxeis. Valida e converte para WebP sem metadados, devolvendo `201 {"image_path":"/api/catalogue-images/<sha256>.webp"}`. GET público serve apenas nomes hash com tipo WebP explícito e cache imutável. Ficheiros em `app/backend/assets/products/`: carregar cria ficheiros locais, não faz commit/push. Incluir imagens relevantes num commit posterior de dados/demo para partilhar; persistir diretório entre deployments.
- GET catálogo devolve `200 {"items":[Product]}`, por nome, sem paginação. POST devolve `201 Product`; GET/PATCH `/{id}` devolvem `200 Product`. Exigem produtor; consultas/alterações filtradas pelo produtor e AMAP autenticados. Imagens são públicas.
- PATCH parcial exige inteiro `expected_version`. Versão ausente/desatualizada: `409 stale_product`. Validação do resultado completo e comparação/incremento atómico da versão. Produto referenciado não pode mudar tipo/unidade: `409 component_in_use`. Sem eliminação.
- Propriedade/campos de sistema proibidos na entrada. Registos inexistentes/externos: 404; dados inválidos: 422; imagem demasiado grande: 413. Erros de domínio: `{"detail":"code"}`; validação automática usa array FastAPI. Interface traduz códigos e usa mensagem genérica para validação de campos/rede.
- `scope(user)` consome atualmente `id` e `amap_id` autenticados. Adaptar ao contexto AMAP ativo fornecido pelo outro programador. Não se alterou o modelo de contas.
- US3 pode reutilizar `app/frontend/src/lib/catalogue.ts` e `catalogue_models.py`. Validar IDs, versões, propriedade e componentes efetivos no servidor; guardar snapshots. Editar catálogo não recalcula ofertas/subscrições; US3 tem de preservar essa fronteira.

### Verificação e limitações

Verificado em 7 de dezembro de 2026: 20 testes backend passaram; build TypeScript/Vite passou; browser validou criação simples/composta, fotografia, edição, persistência após recarregar, idiomas e lista/formulário a 360 px, sem erros de página. Não valida metas de desempenho nem usabilidade com utilizadores representativos.

Evidência: [desktop EN](screenshots/us1-desktop.en.png), [móvel PT](screenshots/us1-mobile.pt.png), [formulário PT](screenshots/us1-form.pt.png), com imagens sintéticas de teste. O [diagrama de atividade](../../artefacts/sprint1/activity-catalogue.pt.mmd) regista autorização, validação e persistência; US1 não gera notificações de eventos.

Em `app/backend`: instalar `requirements-dev.txt` e executar `python -m pytest -q`. Testes em base Mongo compatível em memória; sem integração com MongoDB/Atlas real. Validações entre documentos não são transacionais: alterações estruturais concorrentes exigem transação ou coordenação equivalente antes de produção.

Browser: iniciar Vite em `app/frontend` com `npm run dev`, instalar Chromium com `python -m playwright install chromium` e executar `python tests/browser_catalogue.py` em `app/backend`. Usa rotas reais, identidade de teste e base temporária em memória na porta 8000, sem substituir servidor existente. Imagens sintéticas e capturas em `docs/sprint1/screenshots/`, não dados de produção. Snapshots históricos dependem de US3.

## Fontes e âmbito

- [Enunciado](../assignment/engreq_tp2_2026_27_sprint1.pdf), secção 1.3, US1 e US3: campos do catálogo, produtos simples/compostos e seleção de produtos do catálogo na criação de ofertas.
- [SRS](../srs/latex/amaply-srs.tex), secções 3, 4, 7 e 8: requisitos funcionais, regras de dados, qualidade e localização.
- [Decisões de planeamento](scrum/03_12/planning-meeting-agenda.pt.pdf), secções 4.6 e 6.5: imagens no repositório; preço dos compostos ainda sem resposta.

O SRS descreve ofertas, não um recurso separado de catálogo. Separar definições reutilizáveis de produtos (US1) das condições comerciais de cada período (US3) é uma proposta de desenho que suporta o enunciado. A composição do produto distingue-se dos tipos de oferta do SRS: cabaz sazonal e produto individual (FR-20).

## Critérios de aceitação

| ID | Critério de aceitação observável | Rastreabilidade / estado |
|---|---|---|
| AC1 | Um produtor autenticado pode criar e listar os seus produtos, com identificadores estáveis após guardar. | US1 do enunciado; suporta FR-19. Recurso separado de catálogo proposto. |
| AC2 | Cada produto guardado/consultado inclui nome, descrição breve, fotografia, preço de referência e unidade de entrega. | US1 explícita; FR-19 cobre parcialmente estes campos nas ofertas. |
| AC3 | Um produto pode ser simples ou composto. Um composto pode referenciar produtos do catálogo que continuam selecionáveis individualmente nas ofertas. | US1; representação dos compostos proposta. FR-20 suporta cabazes e produtos individuais. |
| AC4 | A composição do catálogo não fixa o conteúdo de um cabaz sazonal em todas as entregas. | FR-20, FR-22. A composição por entrega fica fora da definição do catálogo. |
| AC5 | Um produtor não pode consultar nem alterar o catálogo privado de outro, mesmo por chamadas diretas à API. É imposto o contexto AMAP autorizado. | Regra derivada para o catálogo, suportando NFR-S-04 e NFR-O-03. |
| AC6 | O preço de referência identifica moeda e aplica-se por unidade de entrega. Mudar idioma não altera preço/unidade guardados; a apresentação respeita a configuração regional. | FR-19, LOC-03, LOC-05, LOC-06; interpretação por unidade proposta. |
| AC7 | Dados inválidos originam erros claros. Componentes existem, pertencem ao mesmo produtor e AMAP e não criam ciclos. | Regras de integridade propostas, suportando FR-19 e DR-04. |
| AC8 | Um produtor pode editar definições sem alterar silenciosamente condições de ofertas ou subscrições existentes. | Comportamento proposto para proteger FR-24 e DR-02. |
| AC9 | Criar/consultar funciona a 360 px, com interface em inglês/português e preservação de acentos nos produtos. | NFR-U-03, LOC-01, LOC-02. |
| AC10 | US3 consulta produtos por ID estável; a criação da oferta volta a validar no servidor a propriedade e autorização AMAP. | US3; FR-19, DR-01, NFR-S-04. |

FR-21 trata quantidades de produção planeadas, não CRUD do catálogo. O mapeamento FR-19/FR-20/FR-21 existente no backlog é parcial; esta tabela precisa a interpretação sem alterar o SRS.

## Resposta de produto proposta

```json
{
  "id": "product-basket-01",
  "amap_id": "amap-porto",
  "producer_id": "producer-01",
  "kind": "composite",
  "name": "Seasonal vegetable basket",
  "description": "A selection of seasonal vegetables.",
  "image_path": "/images/products/vegetable-basket.webp",
  "delivery_unit": "basket",
  "reference_price": { "amount": "15.00", "currency": "EUR" },
  "components": [
    { "product_id": "product-carrot-01", "quantity": "1.5", "unit": "kg" }
  ],
  "version": 1,
  "created_at": "2026-12-07T12:00:00Z",
  "updated_at": "2026-12-07T12:00:00Z"
}
```

Os IDs são ilustrativos; a cenoura referenciada teria de existir. Valores monetários e quantidades usam strings decimais em JSON e aritmética decimal internamente para evitar arredondamentos binários. Não se impõe aqui um formato de armazenamento.

| Campo | Significado / validação propostos |
|---|---|
| `id`, `producer_id`, `amap_id` | Identidade e propriedade controladas pelo servidor. Obter produtor e contexto AMAP autorizado da autenticação; não confiar em propriedade enviada no corpo. A seleção do contexto AMAP segue o contrato do outro programador. |
| `kind` | `simple` ou `composite`; independente do tipo de oferta cabaz sazonal/produto individual de US3. |
| `name`, `description` | Texto Unicode obrigatório, não vazio. Limites de tamanho a escolher/documentar na implementação. |
| `image_path` | Referência obrigatória a imagem gerida no repositório. `/images/products/` é um URL proposto, não uma rota existente. Localização, seleção/carregamento e disponibilização dos ficheiros ainda por definir. |
| `delivery_unit` | Código estável (por exemplo `kg`, `unit`, `basket`) com rótulo traduzido. Unidades iniciais a acordar. |
| `reference_price` | Valor decimal não negativo por unidade de entrega, com moeda explícita. Precisão/arredondamento a acordar; EUR no lançamento segue a hipótese provisória LOC-10. |
| `components` | Vazio para simples. Para compostos, referências a produtos do mesmo produtor/AMAP; quantidade decimal positiva com unidade do produto referenciado quando indicada. Quantidades opcionais podem representar composição variável; obrigatoriedade final em aberto. Sem conversão automática de unidades nem soma de preços. |
| `version` | Inteiro controlado pelo servidor, incrementado nas edições, para snapshots de ofertas e deteção de seleções desatualizadas. |
| `created_at`, `updated_at` | Instantes UTC gerados pelo servidor. |

## Fronteira de API proposta

Todos os caminhos usam o prefixo existente `/api`. São contratos futuros; os endpoints atuais do catálogo são stubs.

| Método e caminho | Finalidade / resposta |
|---|---|
| `GET /api/catalogue` | Listar os produtos do produtor autenticado no contexto AMAP autorizado; `200 {"items": [Product]}`. |
| `POST /api/catalogue` | Criar com campos editáveis; `201 Product`. |
| `GET /api/catalogue/{id}` | Consultar produto autorizado; `200 Product`. |
| `PATCH /api/catalogue/{id}` | Atualizar campos editáveis; `200 Product` com versão incrementada. |

Campos editáveis: `kind`, `name`, `description`, `image_path`, `delivery_unit`, `reference_price`, `components`. Revalidar todo o produto resultante de um patch. Erros propostos: `401` sem autenticação, `403` sem permissão de produtor, `404` produto inexistente ou fora da propriedade/âmbito autorizado, `422` campos/referências inválidos. Paginação, edições concorrentes e formato dos erros a fixar antes da implementação. Eliminação fica fora do contrato inicial até resolver referências históricas.

## O que Joana deve implementar em US3

1. Carregar o catálogo do produtor na AMAP autorizada e selecionar por `product_id`, nunca por nome.
2. Enviar IDs e versões dos produtos com as condições da oferta. Reler produtos no backend, validar produtor/AMAP e comparar versões. Comportamento proposto para seleção desatualizada: devolver `409` e pedir atualização, sem aceitar alterações silenciosamente.
3. Guardar um snapshot gerado pelo servidor por item: ID/versão do produto, nome, descrição, referência de imagem, tipo, definições dos componentes e unidade. Preservar também as definições efetivas dos componentes, para que editar um componente referenciado não reescreva uma oferta existente. Só o número de versão não guarda o histórico.
4. Preencher inicialmente o preço com o preço de referência e guardar separadamente o preço/moeda explicitamente acordados na oferta. Não somar automaticamente preços dos componentes. Alterar o catálogo não recalcula ofertas/subscrições existentes.
5. Gerir período de subscrição, datas escolhidas, disponibilidade por data, tipo de oferta, métodos de pagamento e fracionamento. Validar datas com US2 e disponibilidade segundo FR-19. Estes dados não pertencem aos produtos do catálogo.
6. Preservar a flexibilidade dos cabazes sazonais de FR-20/FR-22; a lista de componentes de referência não garante um cabaz fixo em todas as entregas.

Justificação dos snapshots: preservar condições acordadas (FR-24, DR-02) permitindo manutenção do catálogo. É uma proposta de desenho, não um requisito explícito de armazenamento no SRS. Substituir uma imagem no mesmo caminho pode mudar uma oferta antiga; propõem-se caminhos imutáveis/com versão.

## Decisões por confirmar

| Questão | Impacto |
|---|---|
| Preço fixo do composto ou soma das partes? Podem os componentes ser vendidos na mesma oferta? | Questão 6.5 em aberto. US1 suporta referências independentes; não decide restrições da oferta nem cálculo de preços. |
| Compostos têm de listar componentes/quantidades? Permitem-se compostos dentro de compostos? | Esquema e validação finais; rejeitar ciclos independentemente da política. |
| Unidades, precisão de preços, moeda e política de preço zero? | Entradas e validação monetária. Valores não negativos são uma proposta. |
| Localização, disponibilização e seleção/carregamento de imagens? | `image_path` tem de resolver para um recurso disponível do repositório. |
| Como fornece o modelo de contas revisto uma AMAP ativa e autorizada? | Integrar com o contrato do outro programador sem fixar aqui um único papel/AMAP. |
| Formatos de resposta, conflitos de versão e campos dos snapshots aceites por US3? | Confirmar com Joana antes de considerar final. Não se regista aqui acordo nem contacto com ela. |

## Verificação da integração

Após implementar: criar/listar/consultar produto simples e composto; selecionar um componente individualmente em US3; rejeitar referências de outro produtor/AMAP e ciclos; preservar decimais/unidades ao mudar idioma; criar oferta, editar produtos de origem e confirmar condições históricas inalteradas; rejeitar seleções desatualizadas; verificar ambos os idiomas a 360 px. São verificações planeadas, não resultados de testes concluídos.

## Verificação Atlas posterior (12 de dezembro de 2026)

US1 e US6 passaram verificação Atlas real, incluindo preservação do preço acordado, registo de entrega e repetição segura, sem alterações de código específicas para Atlas. Substitui declarações anteriores de ausência de verificação real. Ver [registo US7](us7-kpi-contract.pt.md) para âmbito, comandos, limpeza e limitações. Credenciais locais e ignoradas.

## Quantidades sazonais dos cabazes (18 de dezembro de 2026)

Fonte: feedback de produtor fornecido por Bendik nesta sessão. Componentes do cabaz continuam editáveis: alterar quantidades exatas, adicionar/remover produtos ou selecionar intervalo aproximado. Cada componente aceita strings decimais opcionais `quantity_min` e `quantity_max`, além de `quantity`. Usar quantidade exata positiva, ambos os limites positivos com mínimo ≤ máximo, ou todos null para composição não especificada. Quantidade exata e intervalo não podem coexistir. Mantêm-se precisão de três casas e validação de unidades. Produtos existentes não exigem migração. Intervalos são estimativas, não garantias de entrega, e não calculam o preço de referência. Edições incrementam versão; snapshots de ofertas/subscrições existentes mantêm-se. US3 já copia dicionários de componentes, incluindo intervalos. Composição por entrega de ofertas já publicadas é separada desta alteração de catálogo. Testes API e browser cobrem criar/editar/recarregar intervalos e rejeitar intervalos inválidos.
