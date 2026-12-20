import assert from 'node:assert/strict';
import {belongsTo,searchUrl,searchVariants,money} from '../src/extensao/catalog.mjs';
const site={host:'catalogo.example'};
assert.equal(searchUrl(site,'a b'),'https://catalogo.example/busca?s=a%20b');
assert.ok(!belongsTo(site,'https://catalogo.example.invalid/'));
assert.ok(searchVariants('Pasta verde | Marca Demo').length>1);
assert.equal(money('R$ 12,50'),1250);
console.log('OK catálogo, domínio, variações e preço');
