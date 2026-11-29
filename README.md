# Guia de Equipamentos para Estomias

Catálogo de equipamentos para estomias urinárias e intestinais, elaborado por Nicole Silva Farias. Os códigos TASY e a padronização se referem ao Hospital Alemão Oswaldo Cruz (HAOC). Site estático feito com [Astro](https://astro.build).

## Páginas

- `/`: apresentação e categorias.
- `/catalogo`: busca, filtros e alternância entre **Tabela** e **Cards**. Os filtros ficam na URL, então dá para compartilhar um link como `/catalogo?flange=57` ou `/catalogo?cat=adjuvantes&v=cards`. Tem botão de imprimir (A4 paisagem).
- `/produto/<id>`: ficha do item com fotos, indicação, características e placas/bolsas compatíveis.

## Onde ficam os dados

Tudo vem de **`src/data/produtos.json`**, um registro por item, com as fotos em `public/produtos/`. Para corrigir um texto ou código, edite o JSON. O site inteiro se atualiza no próximo build.

Campos usados pelos filtros: `componente` (placa, bolsa, peca-unica, adjuvante), `base` (plana, convexa, concava), `efluente` (intestinal, urinaria), `flange` (mm).

A compatibilidade placa ↔ bolsa usa os códigos TASY do campo `kit` das placas: a bolsa cujo `tasy` bate com `kit.bolsaIntestinal` ou `kit.bolsaUrinaria` aparece ligada nas duas fichas.

O JSON foi gerado a partir do Word original com `scripts/importar-docx.py`. Depois das correções manuais, **o JSON passa a ser a fonte**; não rode o script de novo, senão perde as edições.

## Rodar localmente

```bash
npm install
npm run dev      # http://localhost:4321
npm run build    # gera dist/
```

## Publicar na Vercel

Suba o projeto num repositório no GitHub e importe na Vercel. Ela detecta o Astro sozinha (build `npm run build`, saída `dist`).
