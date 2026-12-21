const assert = require('node:assert/strict');
const remaining = require('../static/js/yks.js');
const date=Date.parse('2027-06-18T21:00:00Z');
for (const [ms,d,h,m] of [[1,0,0,1],[60000,0,0,1],[3600000,0,1,0],[86400000,1,0,0],[90120000,1,1,2]]) {
 assert.deepEqual(remaining(date-ms),{days:d,hours:h,mins:m});
}
assert.match(remaining(date).status,/Bugün/);
assert.match(remaining(date+86399999).status,/Bugün/);
assert.match(remaining(date+86400000).status,/geçti/);
console.log('8/8');
