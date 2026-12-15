// LocksMitch: comments under our Facebook Page and @locksmitch.ga posts (Dima 2026-12-14).
// Once a day the Mac reads new comments (comments_list), Claude drafts replies in Dima's voice, the bot shows each one
// in Telegram, and only after Dima taps Yes the Mac posts it (comment_reply). Same key as ig_publish.
// Needs: FB login config with pages_read_user_content + pages_manage_engagement, Instagram scope instagram_business_manage_comments.

var CM_IG_SELF = 'locksmitch.ga';

// POST action=comments_list&key=...&since=<unix seconds>  → {ok, comments:[{platform,id,post_id,post,link,author,text,time,replied}], errors}
function commentsList_(p) {
  if (!publishKeyOk_(p)) return { ok: false, error: 'forbidden' };
  var since = Number(p.since) || (Date.now() / 1000 - 86400), out = [], errors = [];
  try { out = out.concat(cmFacebook_(since)); } catch (e) { errors.push('fb: ' + (e.message || e)); }
  try { out = out.concat(cmInstagram_(since)); } catch (e) { errors.push('ig: ' + (e.message || e)); }
  out.sort(function (a, b) { return a.time < b.time ? -1 : 1; });
  return { ok: true, comments: out, errors: errors };
}

function cmFacebook_(since) {
  var props = PropertiesService.getScriptProperties(), token = props.getProperty('FB_PAGE_TOKEN'), pageId = props.getProperty('FB_PAGE_ID') || FB_PAGE;
  if (!token) throw new Error('not_connected');
  var cf = 'comments.limit(50).order(reverse_chronological){id,message,from,created_time,comments.limit(20){from,message,created_time}}';
  var posts = [];
  [['published_posts', 'id,message,permalink_url,created_time,' + cf], ['video_reels', 'id,description,permalink_url,created_time,' + cf]].forEach(function (q) {
    try { posts = posts.concat(igCall_('get', pageId + '/' + q[0], { fields: q[1], limit: 25 }, token, FB_API).data || []); } catch (e) { if (q[0] === 'published_posts') throw e; }
  });
  var seen = {}, out = [];
  posts.forEach(function (post) {
    ((post.comments && post.comments.data) || []).forEach(function (c) {
      if (seen[c.id]) return; seen[c.id] = 1;
      var t = Date.parse(c.created_time) / 1000;
      if (t < since || (c.from && String(c.from.id) === String(pageId))) return;
      var replies = (c.comments && c.comments.data) || [];
      out.push({ platform: 'fb', id: c.id, post_id: post.id, post: String(post.message || post.description || '').split('\n')[0].slice(0, 100),
        link: post.permalink_url || '', author: (c.from && c.from.name) || 'Facebook user', text: String(c.message || '').slice(0, 800), time: c.created_time,
        replied: replies.some(function (r) { return r.from && String(r.from.id) === String(pageId); }) });
    });
  });
  return out;
}

function cmInstagram_(since) {
  var token = PropertiesService.getScriptProperties().getProperty('IG_TOKEN');
  if (!token) throw new Error('no_token');
  var j = igCall_('get', 'me/media', { fields: 'id,caption,permalink,timestamp,comments.limit(50){id,text,username,from,timestamp,replies{username,from,text,timestamp}}', limit: 25 }, token);
  var out = [];
  (j.data || []).forEach(function (m) {
    ((m.comments && m.comments.data) || []).forEach(function (c) {
      var t = Date.parse(c.timestamp) / 1000, who = cmIgUser_(c);
      if (t < since || who.toLowerCase() === CM_IG_SELF) return;
      var replies = (c.replies && c.replies.data) || [];
      out.push({ platform: 'ig', id: c.id, post_id: m.id, post: String(m.caption || '').split('\n')[0].slice(0, 100), link: m.permalink || '',
        author: who ? '@' + who : 'Instagram user', text: String(c.text || '').slice(0, 800), time: c.timestamp,
        replied: replies.some(function (r) { var u = cmIgUser_(r).toLowerCase(); return !u || u === CM_IG_SELF; }) });   // IG не отдаёт автора у наших ответов (проверено 15.12)
    });
  });
  return out;
}

function cmIgUser_(c) { return String(c.username || (c.from && c.from.username) || ''); }

// POST action=comment_reply&key=...&platform=fb|ig&comment_id=...&message=...  → {ok, id}
function commentReply_(p) {
  if (!publishKeyOk_(p)) return { ok: false, error: 'forbidden' };
  var msg = String(p.message || '').trim(), id = String(p.comment_id || '');
  if (!msg || !/^[\w.-]+$/.test(id)) return { ok: false, error: 'missing' };
  try {
    var props = PropertiesService.getScriptProperties();
    if (p.platform === 'fb') return { ok: true, id: igCall_('post', id + '/comments', { message: msg }, props.getProperty('FB_PAGE_TOKEN'), FB_API).id };
    if (p.platform === 'ig') return { ok: true, id: igCall_('post', id + '/replies', { message: msg }, props.getProperty('IG_TOKEN')).id };
    return { ok: false, error: 'platform' };
  } catch (err) {
    return { ok: false, error: String(err.message || err) };
  }
}
