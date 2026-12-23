var lama = panels();
function pulau(sisi, rata, tebal, tutup) {
  var p = new Panel;
  p.location = sisi; p.height = tebal; p.lengthMode = "fit"; p.alignment = rata;
  p.floating = true; p.hiding = "dodgewindows";
  try { p.opacity = "translucent"; } catch (e) {}
  return p;
}
var kiri = pulau("top", "left", 40);
var m = kiri.addWidget("org.kde.plasma.kickoff");
m.currentConfigGroup = ["General"]; m.writeConfig("icon", IKON);
var tengah = pulau("top", "center", 40);
var j = tengah.addWidget("org.kde.plasma.digitalclock");
j.currentConfigGroup = ["Appearance"];
var set = { dateFormat: "custom", customDateFormat: "ddd, d MMM", dateDisplayFormat: 1, use24hFormat: 2,
            autoFontAndSize: false, fontFamily: "Inter", fontSize: 10, fontWeight: 600 };
for (var k in set) j.writeConfig(k, set[k]);
var kanan = pulau("top", "right", 40);
kanan.addWidget("org.kde.plasma.systemtray");
var dok = pulau("left", "center", 64);
var t = dok.addWidget("org.kde.plasma.icontasks");
t.currentConfigGroup = ["General"];
t.writeConfig("launchers", APP);
t.writeConfig("iconSpacing", 1);
for (var i = 0; i < lama.length; i++) lama[i].remove();
