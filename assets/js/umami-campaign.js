// Lets only approved, non-sensitive campaign codes reach Umami. The tracker's data-exclude-search strips the whole query
// first; this hook then writes back at most one value for each of utm_source, utm_medium and utm_campaign, and only a
// value listed on this script's data-utm-* attributes (1-40 characters of a-z 0-9 - _). Nothing else is ever sent.
(function () {
  "use strict";
  var me = document.currentScript;
  var CODE = /^[a-z0-9][a-z0-9_-]{0,39}$/;
  var FIELDS = ["utm_source", "utm_medium", "utm_campaign"];
  var allow = {};
  FIELDS.forEach(function (f) {
    var raw = (me && me.getAttribute("data-" + f.replace("_", "-"))) || "";
    allow[f] = raw.split(",").map(function (v) { return v.trim(); }).filter(function (v) { return CODE.test(v); });
  });

  function approvedQuery(search) {
    var params = new URLSearchParams(search);
    var out = new URLSearchParams();
    FIELDS.forEach(function (f) {
      var values = params.getAll(f);
      if (values.length === 1 && allow[f].indexOf(values[0]) !== -1) out.set(f, values[0]);
    });
    return out.toString();
  }

  function lkUmamiBeforeSend(type, payload) {
    if (!payload || typeof payload.url !== "string") return payload;
    try {
      var u = new URL(payload.url, location.href);
      u.search = approvedQuery(location.search); // always reset: only approved fields survive
      u.hash = "";
      payload.url = u.toString();
    } catch (e) {
      return null; // an address we cannot rewrite safely is not sent at all
    }
    return payload;
  }

  lkUmamiBeforeSend.approvedQuery = approvedQuery; // used by redirect.js
  window.lkUmamiBeforeSend = lkUmamiBeforeSend;
})();
