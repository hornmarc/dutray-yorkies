// Run with node --test tools/test_puppy_photos.js (no dependencies).
const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname, '../js/main.js'), 'utf8');

async function render(puppy) {
  const target = { innerHTML: '' };
  const context = vm.createContext({
    document: { querySelector: () => null },
    fetch: async () => ({ json: async () => ({ puppies: [puppy] }) }),
  });
  vm.runInContext(source, context);
  context.document.querySelector = selector => selector === '[data-puppies]' ? target : null;
  await vm.runInContext('loadPuppies()', context);
  return target.innerHTML;
}

const puppy = { name: 'Test Puppy', gender: 'Female', status: 'Available', description: 'Friendly puppy', photo: '/images/main.jpg' };

test('existing single-photo records retain one image and listing details', async () => {
  for (const photo2 of [undefined, '', null]) {
    const html = await render({ ...puppy, photo2 });
    assert.equal((html.match(/<img /g) || []).length, 1);
    assert.match(html, /src="\/images\/main.jpg"/);
    assert.match(html, /Available/);
    assert.match(html, /Friendly puppy/);
  }
});

test('optional second photo appears after main photo with distinct alt text', async () => {
  const html = await render({ ...puppy, photo2: '/images/second.jpg' });
  assert.equal((html.match(/<img /g) || []).length, 2);
  assert.ok(html.indexOf('/images/main.jpg') < html.indexOf('/images/second.jpg'));
  assert.match(html, /alt="Second photo of Test Puppy the Yorkie puppy" loading="lazy"/);
});

test('placeholder and existing video continue working with a second photo', async () => {
  const html = await render({ ...puppy, photo: '', photo2: '/images/second.jpg', videoFile: '/videos/test.mp4' });
  assert.match(html, /src="\/images\/uploads\/placeholder-puppy.jpg"/);
  assert.match(html, /<video controls/);
  assert.match(html, /src="\/videos\/test.mp4"/);
  assert.match(html, /\/images\/second.jpg/);
});
