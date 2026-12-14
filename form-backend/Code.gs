// LocksMitch: estimate form from new.locksmitch.com -> email.
var TO = 'info@locksmitch.com';
var SUBJECT = 'Estimate request';
var MAX_PER_HOUR = 40;

function doPost(e) {
  var p = (e && e.parameter) || {};
  if (p.action === 'ig_publish') return out(igPublish_(p)); // posting to @locksmitch.ga, key-protected (Instagram.gs)
  if (p.action === 'fb_publish') return out(fbPublish_(p)); // posting to the Facebook Page, same key (Facebook.gs)
  if (p.action === 'ig_recent') return out(igRecent_(p));   // last posts of @locksmitch.ga, read-only, same key (Instagram.gs)
  if (p.action === 'comments_list') return out(commentsList_(p));   // new comments under FB Page + IG posts, read-only (Comments.gs)
  if (p.action === 'comment_reply') return out(commentReply_(p));   // reply to one comment after Dima's yes (Comments.gs)
  if (p.company) return out({ ok: true }); // honeypot field, bots fill it

  var name = clean(p.name, 80);
  var phone = clean(p.phone, 40);
  var vehicle = clean(p.vehicle, 120);
  var service = clean(p.service, 60);
  var page = clean(p.page, 200);
  var srcRef = clean(p.src_ref, 300), srcLand = clean(p.src_land, 300);
  var secondKey = clean(p.second_key, 10) === 'yes';
  if (!name || !phone || !vehicle) return out({ ok: false, error: 'missing' });
  if ((phone.match(/\d/g) || []).length < 7) return out({ ok: false, error: 'phone' });

  var cache = CacheService.getScriptCache();
  var count = Number(cache.get('sent') || 0);
  if (count >= MAX_PER_HOUR) return out({ ok: false, error: 'busy' });
  cache.put('sent', String(count + 1), 3600);

  var when = Utilities.formatDate(new Date(), 'America/New_York', 'MMM d, yyyy h:mm a');
  var body = [
    'New estimate request from the website',
    '',
    'Service: ' + (service || '-'),
    (service === 'All keys lost' ? 'Second key (50% off): ' + (secondKey ? 'YES, wants a second key' : 'no') : null),
    'Vehicle: ' + vehicle,
    'Name: ' + name,
    'Phone: ' + phone,
    '',
    'Sent: ' + when + ' (Atlanta time)',
    'Page: ' + (page || 'locksmitch.com'),
    'Came from: ' + (srcRef || 'direct'),
    'First page: ' + (srcLand || '-')
  ].filter(function (x) { return x !== null; }).join('\n');

  MailApp.sendEmail({ to: TO, subject: SUBJECT, body: body, name: 'LocksMitch website' });
  return out({ ok: true });
}

function doGet(e) {
  if (e && e.parameter && e.parameter.feed === 'instagram') return out(instagramFeed_());
  if (e && e.parameter && e.parameter.ig === 'login') return instagramLoginPage_();
  if (e && e.parameter && e.parameter.fb === 'login') return facebookLoginPage_();
  if (e && e.parameter && e.parameter.code) return /^fb_/.test(e.parameter.state) ? facebookCallback_(e.parameter) : instagramCallback_(e.parameter);
  return ContentService.createTextOutput('LocksMitch estimate form endpoint is running.');
}

// Run once from the editor to grant the "send email" permission.
function authorize() {
  Logger.log('Emails left today: ' + MailApp.getRemainingDailyQuota());
}

function out(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}

function clean(v, max) {
  return String(v || '').replace(/[\r\n\t]+/g, ' ').trim().slice(0, max);
}
