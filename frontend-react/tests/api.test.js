import test from 'node:test';
import assert from 'node:assert/strict';
import {safeUrl,describeError,startResearch,api,getPdf,ApiError} from '../src/api.js';
test('source URLs only accept HTTP(S)',()=>{
 assert.equal(safeUrl('javascript:alert(1)'),null);
 assert.equal(safeUrl('https://example.com'), 'https://example.com/');
 assert.equal(safeUrl('file:///tmp/test'),null);
});
test('provider failures get actionable messages',()=>{
 assert.match(describeError(503),/temporarily unavailable/);
 assert.match(describeError(500),/FastAPI terminal/);
 assert.equal(describeError(422,[{msg:'Missing field'}]),'Missing field');
});
test('rejects invalid query and invalid upload before sending',()=>{
 assert.throws(()=>startResearch('hi'),ApiError);
 assert.throws(()=>startResearch('A valid question here',new File(['x'],'file.txt')),ApiError);
 assert.throws(()=>startResearch('A valid question here',new File([],'file.csv')),ApiError);
});
test('JSON and upload requests preserve existing FastAPI contract',async t=>{
 const calls=[];
 t.mock.method(globalThis,'fetch',async(url,opts)=>{calls.push({url,opts});return Response.json({id:'test'})});
 await startResearch('A valid question here');
 assert.equal(calls[0].url,'/api/research');
 assert.deepEqual(JSON.parse(calls[0].opts.body),{query:'A valid question here',csv_data:null});
 await startResearch('A valid question here',new File(['a,b\n1,2'],'file.csv'));
 assert.equal(calls[1].url,'/api/research/upload');
 assert.equal(calls[1].opts.body.get('file').name,'file.csv');
 assert.equal(calls[1].opts.headers,undefined);
});
test('PDF bytes verified and HTTP errors interpreted',async t=>{
 t.mock.method(globalThis,'fetch',async()=>new Response('%PDF-1.4\n%%EOF',{headers:{'Content-Type':'application/pdf'}}));
 assert.match(await (await getPdf('test')).text(),/^%PDF-/);
 globalThis.fetch=async()=>new Response('not a PDF',{headers:{'Content-Type':'application/pdf'}});
 await assert.rejects(getPdf('test'),/valid PDF/);
 globalThis.fetch=async()=>Response.json({detail:'unavailable'},{status:503});
 await assert.rejects(api('/health'),/temporarily unavailable/);
});
