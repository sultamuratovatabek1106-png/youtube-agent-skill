---
name: qaraqalpaq-tili
description: Use whenever writing, translating, editing or proofreading Karakalpak (Qaraqalpaq tili, qaraqalpaqsha) in Latin or Cyrillic script. Prevents mixing in Kazakh, Kyrgyz, Uzbek and Turkish words, suffixes and letters; gives orthography and grammar rules from school textbooks and checks words against the 7-volume Karakalpak explanatory dictionary. Каракалпакский язык: написать, перевести, проверить текст или субтитры на каракалпакском (латиница и кириллица).
---

<!-- Bul fayl tools/build.mjs penen jasaladı (úlgi: tools/SKILL.template.md). Qolda ózgertpeń. -->

# Qaraqalpaq tili

## Tártip
1. Tómendegi eń zárúr qaǵıydalar tiykarǵı bólim. `reference/05-leksika.md` faylın (86 KB) tolıq oqıma: basqa tillerdiń aralasıwın `check.mjs` tutadı (ishinde tolıq interference kestesi bar). Bir sózdi tekseriw ushın faylda sol sózdi izle, mısalı: `grep -n "menen" reference/05-leksika.md`.
2. Tekstti latın álipbesinde (2016) jaz. Paydalanıwshı kirillde jazsa yamasa «kirillshe» dese, juwaptı kirillde qaytar: w háribi hámme jerde «ў» (hesh qashan «у» emes).
3. Tayın tekstti tekser (komandalar skill papkasınan, `.claude/skills/qaraqalpaq-tili`, iske túsiriledi): `node scripts/check.mjs "tekst"` (kirill de boladı). Basqa tilden kelgen sózlerdi mindetli dúzet; «sózlikte joq» sózlerdi tek haqıyqıy qáte bolsa dúzet.
4. Kirillge ótkeriw: `node scripts/check.mjs --to-kirill "tekst"`. Sózdiń mánisi: `node scripts/check.mjs --soz <sóz>`.

## Eń zárúr qaǵıydalar
Qaǵıyda: 34 hárip: a á b d e f g ǵ h x ı i j k q l m n ń o ó p r s t u ú v w y z sh c ch. ş ç ğ ä ö ü ý ň ŋ joq: ş → sh, ğ → ǵ, ä → á, ö → ó, ü → ú, ý → y, ň/ŋ → ń.
Durıs: qanday, úy · Qáte: qandaý, üy

Qaǵıyda: ı hám i — bólek háripler: ı juwan sózde, i jińishke sózde. Úlken ı — Í, úlken i — I (İ joq).
Durıs: ushın, bılay, biz, Íqlas · Qáte: úshin, ushin, Iqlas

Qaǵıyda: á, ó, ú, ǵ, ń belgisi túsip qalsa, sóz qáte yamasa basqa sóz boladı.
Durıs: qáte, kóp, sóz · Qáte: qate, kop, kób

Qaǵıyda: Esitilgen jerde, ásirese dawıslıdan keyin, w jazıladı; esitilmegen jerge qosılmaydı.
Durıs: awıl, juwap, barıw, ushın · Qáte: auıl, juap, uwshın

Qaǵıyda: Tek sóylewde ózgeretuǵın sesler jazılmaydı: sóz imla boyınsha jazıladı. Jazıwda da ózgeretuǵın sesler: Q-02-009, Q-02-010, Q-02-012.
Durıs: basshı, bólek, orın, qara at · Qáte: bashshı, bólók, orun, qarat

Qaǵıyda: o, ó, u, ú tiykarınan tek birinshi buwında jazıladı; qırǵızshadaǵıday erinlik úylesim joq.
Durıs: orın, búgin, ushın, júrek · Qáte: orun, búgún, úchún, júrók

Qaǵıyda: Túbirdiń sońǵı buwını juwan bolsa — qosımtanıń juwan túri (a, ı), jińishke bolsa — jińishke túri (e, i).
Durıs: kitaplar, aynadan, gúller, etikler · Qáte: kitapler, aynaden, gúllar

Qaǵıyda: p, q, k-ǵa pitken sózge dawıslıdan baslanǵan qosımta jalǵansa, p → b, q → ǵ, k → g.
Durıs: mektebi, qosıǵı, etigi · Qáte: mektepi, qosıqı, etiki

Qaǵıyda: Sóylewde túsip qalatuǵın sesler jazıwda tolıq jazıladı.
Durıs: balalar, alǵan, alıptı · Qáte: ballar, aǵan, aptı

Qaǵıyda: Kóplik tek -lar (juwan) / -ler (jińishke); -dar, -der, -tar, -ter jazılmaydı.
Durıs: kitaplar, qızlar, gúller, sózler · Qáte: kitaptar, qızdar, gúlder, baldar

Qaǵıyda: Almasıq kópligi: bizler, sizler, olar (ol + lar, l túsedi).
Qáte: bizder, sizder, siler

Qaǵıyda: Tartım: dawıslıdan soń -m, -ń, -sı/-si, -mız/-miz, -ńız/-ńiz; dawıssızdan soń -ım/-im, -ıń/-iń, -ı/-i, -ımız/-imiz, -ıńız/-ińiz.
Durıs: balam, balası, kitabım, úyimiz, ákeńiz

Qaǵıyda: Iyelik -nıń/-niń, -dıń/-diń, -tıń/-tiń; barıs -ǵa/-ge, -qa/-ke, -a/-e; tabıs -nı/-ni, -dı/-di, -tı/-ti, -n; shıǵıs -nan/-nen, -dan/-den, -tan/-ten; orın -da/-de, -ta/-te. III bet tartımınan soń orın -nda/-nde (úyinde).
Durıs: balanıń, mekteptiń, kitapqa, kitaptı, qaladan, mektepte

Qaǵıyda: Betlik: I -man/-men, -mız/-miz; II -sań/-seń, -sız/-siz; III jalǵawsız. Ótken máhál -dı/-di-den soń: -m, -ń, -q/-k, -ńız (bardım, oqıdıń, oqıdıq). -mın/-min, -sıń/-siń jazılmaydı.
Durıs: baraman, oqıwshıman, barasań, oylaymız · Qáte: baramın, barasıń

Qaǵıyda: Ótken: -dı/-di (keldi); házirgi: -ıp/-ip + atır (islep atır); keler: -a/-e/-y + dı/di (isleydi). Kómekshi jatır → atır (tolıq feyil jatır durıs).
Qáte: istep jatır, ishlayapti, geliyor

Qaǵıyda: Atawısh feyil -ıw/-iw, -w (oqıw, keliw, islew); -maq/-mek siyrek. -u, -ish, -moq, -mak jazılmaydı.
Qáte: oqu, jazu, yozish, gelmek

Qaǵıyda: Kelbetlik feyil: -ǵan/-gen, -qan/-ken; -ar/-er, -r; -a/-e/-y + tuǵın (jińishke sózde de -tuǵın); -jaq.
Durıs: biletuǵın, isleytuǵın, jazatuǵın · Qáte: isleydiǵin, ósetin, keletin

Qaǵıyda: men: meniń, maǵan, meni, mennen, mende; ol: onıń, oǵan, onı, onnan, onda.
Qáte: menin, maga, odan

Qaǵıyda: Qazaqsha emes: úshin→ushın, nemese→yamasa, qazir→házir, qate→qáte, kób→kóp, dúken→dúkan, qızmet→xızmet, jaylı→haqqında («qolaylı» mánisi durıs), osı→usı, kezdesiw→ushırasıw, surap→sorap, lekin→biraq; tegin→biypul, taratıw→tarqatıw (eskertiw).
Hápte: dúyshembi, siyshembi, sárshembi, piyshembi, juma, shembi, ekshembi.

Qaǵıyda: Ózbekshe emes: uchun→ushın, bilan→menen, yaxshi→jaqsı, kerak→kerek, faol→aktiv, narx→baha, xato→qáte, ertalab→azanda, eslatma→eske salıw, emas→emes, hozir→házir, yoki→yamasa, eng→eń, ertaga→erteń, kabi→sıyaqlı, yangi→jańa, malumot→maǵlıwmat, yordam→járdem.

Qaǵıyda: Túrkshe emes: için→ushın, değil→emes, şimdi→házir, bugün→búgin, evet→awa, nasıl→qalay, çok→kóp, var→bar, yok→joq, gibi→sıyaqlı, yerde→jerde, sonra→keyin, önce→aldın, çünkü→sebebi, kadar→shekem.

Qaǵıyda: Qırǵızsha emes: üchün/úchún→ushın, bügün/búgún→búgin, jakshı→jaqsı, emne→ne, kanday→qanday, siler→sizler/senler, birok→biraq, menin→meniń, maga→maǵan, choń→úlken, raxmat→raxmet, ooba→awa.

Qaǵıyda: Qazaqsha emes: oqushı→oqıwshı, muǵalim→muǵallim, arqılı→arqalı, sekildi→sıyaqlı, odan→onnan (eskertiw), árbir→hárbir, búkil→pútkil, ǵasır→ásir, ǵalım→alım, memleket→mámleket, keyde→geyde, sizder→sizler, sondıqtan→sonlıqtan, osılay→usılay.
Sanlar: jigirma, otız, qırq, eliw, alpıs, jetpis, júz, mıń (jiyırma, elu emes).
Ay atları: yanvar…dekabr; qazaqsha qańtar, aqpan, mamır, mawsım, shilde, jeltoqsan — rásmiy tekstte rásmiy at qollanıladı; eskertiw beriledi.

Qaǵıyda: Qosımta: -dar/-tar→-lar/-ler (kitaplar); -u→-ıw (oqıw); -mın→-man, -sıń→-sań (baraman); -tin, -diǵin→-tuǵın (isleytuǵın); kómekshi jatır, -yapti, -moqda, -iyor→-ıp atır (islep atır), tolıq feyil jatır durıs; -ish, -mak→-ıw (jazıw); -up→-ıp, -nin→-niń (bolıp, meniń).

Qaǵıyda: Dawıslıdan keyingi u → w: awıl, juwap, dawıs, sawda, taw (auıl emes). Álipbede joq: ý ş ç ğ ä ö ü ň ŋ, o‘ g‘, і ұ һ (Q-01-001).

Qaǵıyda: Birgelkili aǵzalar arasına útir qoyıladı; hám, jáne, menen, da/de baylanıstırsa, útir qoyılmaydı.
Durıs: qálem, qaǵaz, kitap · Áwezbay menen Gúlziyra keldi.

Qaǵıyda: Baslawısh hám bayanlawısh ekewi de atlıq bolsa (yamasa baslawısh bul, ol bolsa), arasına sızıqsha (–) qoyıladı; kelbetlik bayanlawıshtan aldın qoyılmaydı.
Durıs: Densawlıq – tereń baylıq. Bul – student. Taw biyik.

Qaǵıyda: Tırnaqsha « »: citata, shıǵarma, gazeta, kárxana, marka atları. Brend atı ózgermeydi: TexnoPOS, Telegram.

Qaǵıyda: Kúndelikli tekst: qısqa gápler, ápiwayı sózler; orıs/ózbek sózleri aralaspaydı (tek sklad, tovar, perevod, kassa, chek).
Durıs: Bul tovar skladta joq.

Qaǵıyda: Kirillde: á ә, ǵ ғ, h ҳ, x х, ı ы, i и, j ж, q қ, ń ң, ó ө, u у, ú ү, w ў, y й, c ц, sh ш, ch ч, ya я, yu ю, yo ё; basqa háripler orıs háriplerindey.

Qaǵıyda: w kirillde hámme jerde ў; у tek u.
Durıs: аўыл, жуўап, Ўатан · Qáte: ауыл, жуап

Qaǵıyda: ı-nıń bas háribi Í (I emes): Í ↔ Ы, I ↔ И.
Durıs: Ídıs – Ыдыс, QALÍŃ – ҚАЛЫҢ

Qaǵıyda: Kirillde jazıw: aldın latında jaz, check.mjs penen tekser, --to-kirill menen ótker; brend atların latınsha qaldır (TexnoPOS, Telegram).

Qaǵıyda: Birge: hárkim, hárbir, heshkim, birneshe, bıyıl, QMUǵa. Bólek: hár kúni, bul jerde, alıp kel, jaza ma, bara ǵoy, men ǵana. Defis: ata-ana, kem-kem, sonday-aq, 5-klass.
Qáte: hár kim, buyerde, ákel, jazama, QMU-ǵa

Qaǵıyda: Kóp sózli mákeme, oqıw orını, bayram atında tek birinshi sóz bas hárip; mámleket, joqarı shólkem atında hár sóz. ulı, qızı — kishi hárip.
Durıs: Qaraqalpaq mámleketlik universiteti, Nawrız bayramı, Ózbekstan Respublikası · Qáte: Qaraqalpaq Mámleketlik Universiteti

