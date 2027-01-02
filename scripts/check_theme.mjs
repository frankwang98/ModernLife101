// Verify generated entry points and the common theme controller without browser dependencies.
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { join, dirname, resolve } from 'node:path';
import vm from 'node:vm';

const site=resolve('site');
const pages = dir => readdirSync(dir,{withFileTypes:true}).flatMap(entry =>
  entry.isDirectory()?pages(join(dir,entry.name)):entry.name.endsWith('.html')?[join(dir,entry.name)]:[]);
const htmlPages=pages(site);
for(const page of htmlPages){
  const html=readFileSync(page,'utf8');
  assert.equal((html.match(/id="theme-toggle"/g)||[]).length,1,page);
  const script=html.match(/<script src="([^"]+theme\.js\?v=1|theme\.js\?v=1)"><\/script>/);
  assert.ok(script,page);
  assert.equal(resolve(dirname(page),script[1].split('?')[0]),join(site,'theme.js'),page);
  assert.ok(html.indexOf(script[0])<html.indexOf('rel="stylesheet"'),page+' must set theme before paint');
  assert.ok(html.includes('style.css?v=7'),page);
  assert.ok(!html.includes('id="topic-theme"'),page);
}
assert.ok(htmlPages.length>=2);
const js=readFileSync(join(site,'theme.js'),'utf8');
const storage = new Map([['modernlife-topic-theme','dark']]);
function makePage(lang='zh-CN',dark=false,blocked=false){
  const root={dataset:{},lang};
  const meta={setAttribute(k,v){this[k]=v;}};
  const button={hidden:true,setAttribute(k,v){this[k]=v;},addEventListener(k,f){this[k]=f;}};
  const events={};
  const media={matches:dark,addEventListener(k,f){this[k]=f;}};
  const document={documentElement:root,querySelector:()=>meta,getElementById:()=>button,addEventListener(k,f){events[k]=f;}};
  vm.runInNewContext(js,{document,localStorage:{getItem(k){if(blocked)throw Error();return storage.get(k)||null;},setItem(k,v){if(blocked)throw Error();storage.set(k,v);}},matchMedia:()=>media,addEventListener(k,f){events[k]=f;}});
  events.DOMContentLoaded();
  return {root,meta,button,events,media};
}
const one=makePage();
assert.equal(one.root.dataset.theme,'dark');assert.equal(storage.get('modernlife-theme'),'dark');
assert.equal(one.button.textContent,'☾ 黑夜');assert.equal(one.meta.content,'#151d19');
one.button.click();assert.equal(one.root.dataset.theme,'system');
one.media.matches=true;one.media.change();assert.equal(one.meta.content,'#151d19');
one.media.matches=false;one.media.change();assert.equal(one.meta.content,'#f5f3eb');
const two=makePage('en',true);assert.equal(two.button.textContent,'◐ System');
two.button.click();assert.equal(two.root.dataset.theme,'light');
assert.equal(two.meta.content,'#f5f3eb');
one.events.storage({key:'modernlife-theme'});assert.equal(one.root.dataset.theme,'light');
two.button.click();assert.equal(two.root.dataset.theme,'dark');
one.events.pageshow();assert.equal(one.root.dataset.theme,'dark');
const privatePage=makePage('en',false,true);privatePage.button.click();
assert.equal(privatePage.root.dataset.theme,'light');privatePage.button.click();assert.equal(privatePage.root.dataset.theme,'dark');
assert.equal(privatePage.meta.content,'#151d19');
console.log(`Checked ${htmlPages.length} generated pages, early theme, language labels, migration, storage changes, system preference and blocked storage.`);
