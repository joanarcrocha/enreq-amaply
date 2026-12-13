# US3: oferta de produtos num período de subscrição

[English](us3-offer-contract.en.md)

Responsável: Joana Rocha. Escrito a 12 de dezembro de 2026 sobre o branch `US5` (US1 e US6 do Bendik, US2, US4 e US5 do Rodrigo).

**Estado: implementada no branch `US3`; ainda não revista pelo Bendik nem pelo Rodrigo, nem validada com o cliente.** Tudo o que está marcado como *pressuposto* é uma escolha de desenho feita para entregar o Sprint 1 e consta dos pontos em aberto no fim.

História (enunciado, secção 1.3): como Produtor, quero criar a oferta de produtos no período de subscrição definido pela gestão da AMAP, escolhendo as datas de entrega, os produtos do meu catálogo, os meios de pagamento e as respetivas prestações. Rastreabilidade: SRS FR-19, FR-20, FR-43 e FR-44.

## API (`/api/offers`)

| Método e caminho | Papel | Finalidade |
|---|---|---|
| `POST /api/offers` | produtor | Criar `{period_id, collection_point, items:[{product_id, product_version, unit_price?, delivery_dates[]}], payment_methods[], installment_options[], publish?}`. `201` |
| `POST /api/offers/{id}/publish` | produtor (dono) | Publicar um rascunho. `409 already_published` se já estiver publicada |
| `GET /api/offers` | produtor: as suas; coordenador: todas da AMAP | Lista, mais recentes primeiro; `?period_id=` opcional |
| `GET /api/offers/{id}` | produtor (dono), coordenador | Uma oferta; `404 offer_not_found` se não existir, for de outro produtor ou de outra AMAP |

Erros (`{"detail": código}`): `404 period_not_found`, `409 period_closed`, `422 product_not_in_catalogue`, `409 stale_product`, `422 date_not_in_period`, `422 duplicate_date`, `422 duplicate_product`, `404 offer_not_found`, `409 already_published`. A validação de campos devolve o `422` habitual do FastAPI.

## Regras e razões

| Regra | Razão / fonte |
|---|---|
| A AMAP e o produtor vêm do utilizador autenticado, nunca do corpo do pedido. Produtos, períodos e ofertas de outro produtor ou AMAP não são encontrados. | Regra do esqueleto (multi-AMAP) e NFR-S-04 |
| O período tem de pertencer à AMAP e não pode ter terminado. É possível criar a oferta antes de o período começar. | História: a oferta é feita "no período de subscrição definido pela gestão da AMAP". Criá-la antes do início permite que os coprodutores a vejam a tempo. *Pressuposto* |
| As datas de entrega escolhem-se por produto e têm de ser datas de entrega do período (US2). | História ("escolhendo as datas de entrega"); a US4 recusa datas que não estejam oferecidas para o produto |
| Os produtos selecionam-se por `product_id` e `product_version`. Uma versão diferente significa que o catálogo mudou depois de o produtor o carregar: `409 stale_product`, e a página volta a carregar o catálogo. | Contrato da US1, "What Joana should implement in US3", pontos 1 e 2 |
| Cada item guarda uma fotografia do produto no momento da oferta: nome, unidade, descrição, imagem, tipo, componentes (com nomes e versões) e o preço de referência do catálogo. Alterações posteriores ao catálogo não mudam a oferta. Uma oferta publicada não pode ser editada. | Contrato da US1, ponto 3; FR-24 e DR-02 (os termos acordados mantêm-se) |
| O preço da oferta (`unit_price`) começa com o preço de referência do catálogo e o produtor pode alterá-lo. Os preços de produtos compostos não são somados. | Contrato da US1, ponto 4; a questão 6.5 do planning continua em aberto |
| `offer_type` é `seasonal_basket` quando o produto é composto ou vendido ao cabaz, e `individual_product` nos restantes casos. | FR-20 (dois tipos de oferta). A correspondência é um *pressuposto* |
| Meios de pagamento: `mbway` e `transfer`. | FR-44: MB Way e transferência são Must; o SRS regista que o numerário não é usado. PayPal e Apple Pay (Could) ficam de fora |
| Opções de prestações: números inteiros de 1 a 12, sem repetições; a interface oferece 1, 2, 3, 4, 6 e 12. | FR-43 (pagamento em prestações). O limite de 12 (mensal ao longo de um ano) é um *pressuposto* |
| Um ponto de recolha por oferta. | Os contratos da US4 e da US6 precisam de exatamente um por alocação |
| `publish: false` guarda um rascunho que a US4 não mostra; é publicado mais tarde. Sem o campo, a oferta é publicada de imediato. | Permite ao produtor preparar a oferta antes de os coprodutores a verem. A US4 só mostra `status: "published"` |

## Documento da oferta (coleção `offers`)

Os campos lidos pela US4 seguem exatamente a proposta do Rodrigo no [contrato da US2, US4 e US5](us2-us4-us5-contract.pt.md), secção sobre o que a US4 lê da oferta. Os restantes campos são acréscimos e não alteram o que a US4 lê.

```jsonc
{
  "_id": "9f1c...",                       // texto (uuid4): a US4 constrói "<offer_id>:<coproducer_id>"
  "amap_id": "amap-porto", "producer_id": "<_id do utilizador>", "producer_name": "Paulo Producer",
  "period_id": "<_id do período em texto>", "period_name": "Inverno 2027",
  "status": "published",                   // ou "draft"
  "collection_point": "Porto, Rua das Flores 12",
  "items": [{
    "product_id": "<_id do produto>", "product_name": "Cenouras", "unit": "kg",
    "unit_price": { "amount": "2.50", "currency": "EUR" },
    "delivery_dates": ["2027-01-15", "2027-01-29"],
    "offer_type": "individual_product",
    "product_version": 1, "description": "...", "image_path": "/api/catalogue-images/<sha256>.webp",
    "kind": "simple", "components": [], "reference_price": { "amount": "2.50", "currency": "EUR" }
  }],
  "payment_methods": ["mbway", "transfer"], "installment_options": [1, 3],
  "created_at": "2026-12-12T18:00:00+00:00", "published_at": "2026-12-12T18:00:00+00:00"
}
```

Diferença em relação à proposta: os testes da US4 usam os meios de pagamento `cash` e `platform`. A US3 só cria `mbway` e `transfer` (FR-44). A US4 aceita qualquer meio que conste da oferta, por isso nada parte, e a sua interface já tem texto para ambos.

## Interface

Página `Offers` (`frontend/src/pages/Offers.tsx`), só para produtores, em EN/PT. O produtor escolhe um período aberto, indica o ponto de recolha, seleciona produtos do catálogo (preço preenchido com o de referência; todas as datas de entrega do período marcadas), meios de pagamento e opções de prestações, e depois publica ou guarda um rascunho. "As minhas ofertas" lista as ofertas com o seu estado e permite publicar rascunhos.

## Verificação e limites

- 23 testes da API (`tests/test_offers.py`), com a mesma base de dados em memória das outras histórias, passaram a 12 de dezembro de 2026. Um deles cria uma oferta pela US3 e subscreve-a pela US4 do Rodrigo (`total_amount` 7.10). Todos os testes do backend (144) passaram, tal como o build TypeScript/Vite.
- Verificação no browser a 12 de dezembro de 2026 (Playwright, base de dados descartável, dados sintéticos, apagada no fim): o produtor criou e publicou uma oferta; o coprodutor viu-a na US4 com os preços e datas escolhidos; a 360 px em português sem scroll horizontal; sem erros na página. Evidência: [formulário EN](screenshots/us3-form.en.png), [telemóvel PT](screenshots/us3-mobile.pt.png), [oferta lida pela US4](screenshots/us4-reads-us3.en.png). Diagrama de atividade: [EN](../../artefacts/sprint1/activity-offer.en.mmd), [PT](../../artefacts/sprint1/activity-offer.pt.mmd).
- Sem teste da US3 contra o Atlas real.
- Não coberto: editar ou retirar uma oferta, quantidade disponível por entrega (o FR-19 refere-a; a US4 não verifica limites), notificar os coprodutores quando uma oferta é publicada, o calendário das prestações (datas e montantes).

## Pontos em aberto

| Ponto | Usado por agora | Quem |
|---|---|---|
| Pode criar-se uma oferta antes de o período começar, ou só durante? | Permitido até ao fim do período | Cliente |
| Número máximo de prestações | 12 | Cliente |
| Cabaz sazonal ou produto individual: quem decide? | Deduzido do produto do catálogo | Cliente / Bendik |
| Quantidade disponível por entrega (FR-19) | Não registada | Cliente / Rodrigo (a US4 teria de a fazer cumprir) |
| Preço de um produto composto (planning 6.5) | Definido pelo produtor; preço de referência pré-preenchido | Cliente |
| Uma oferta publicada pode ser editada ou retirada depois de haver subscrições? | Não | Cliente |
