const LONG = 'Supercalifragilisticexpialidocious'.repeat(12);
const NUM = '123456789012345678901234567890';
const q = new URLSearchParams(location.search).get('state') || 'populated';
const root = document.getElementById('root');
const rows = (n) => Array.from({length: n}, (_, i) => `<tr><td>Item ${i + 1}</td><td class="num">${(i + 1) * 1234}</td></tr>`).join('');
const views = {
  populated: () => `<h1>Orders</h1><table><tr><th>Name</th><th>Total</th></tr>${rows(5)}</table><p><button>Refresh</button></p>`,
  mobile: () => views.populated(),
  empty: () => `<h1>Orders</h1><p>No orders yet.</p><p><button>Create the first order</button></p>`,
  loading: () => `<h1>Orders</h1><div class="skeleton"></div><div class="skeleton"></div><div class="skeleton"></div>`,
  error: () => `<h1>Orders</h1><div class="alert" role="alert">Could not load the orders.</div><p><button>Try again</button></p>`,
  'worst-case-text': () => `<h1>${LONG}</h1><div class="card"><p>${LONG}</p></div><p>${'Lorem ipsum dolor sit amet. '.repeat(40)}</p>`,
  'worst-case-number': () => `<h1>Orders</h1><table><tr><th>Name</th><th>Total</th></tr><tr><td>Item</td><td class="num">${NUM}</td></tr></table>`,
};
root.innerHTML = (views[q] || views.populated)();

setTimeout(() => { const i = document.createElement('img'); i.src = 'data:image/gif;base64,R0lGODlhAQABAAAAACw='; i.style.cssText = 'display:block;width:320px;height:400px;background:#e5e7eb'; document.querySelector('h1').before(i); }, 400);
