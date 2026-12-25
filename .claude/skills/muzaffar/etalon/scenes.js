/* ЭТАЛОН: одобренный ролик (64 с, «3 ошибки в ремонте»), переписанный на функции движка. Смотри ритм и приёмы, слова не копируй.
   Клипы: mon mo2 деньги, mat материал, job работа, good bad ремонт, oboy обои, lam ламинат, clk время, mes замер, plan планировка, l1 покраска. */
BO.config({dur:64.333});
// части: крючок → 1 → 2 → 3 → вывод → вопрос зрителю → аккаунт. Склейки спрятаны под лентой.
[3.13,15.8,31.73,50.13,54.6].forEach(BO.swoosh);

// крючок
BO.over(3.13,[[.06,'Remont','blue'],[2.02,'3 qátelik','yellow',{drip:1}]]);
BO.buckets(2.2,3.3,3,{step:.16});
// 1. без сметы
BO.over(5.4,[[3.36,'1-qátelik','yellow'],[4.12,'Rejesiz','blue',{y:292}]]);
BO.card(6.9,10.4,'Material','mat',{slot:'l',mark:[[7.15,'?'],[9.8,'?','red']],gray:9.8});
BO.card(8.3,10.4,'Jumıs','job',{slot:'r',mark:[[8.55,'?'],[9.8,'?','red']],gray:9.8});
BO.title(11.92,13.28,'Shıǵın',{clip:'mon',clipAt:11.25});
BO.card(13.5,15.8,'','good',{slot:'l',gray:15.1,line:15.1});
BO.card(14.86,15.8,'','bad',{slot:'r',mark:[[15.16,'x']]});
// 2. смотрят только на цену
BO.over(19.02,[[15.98,'2-qátelik','yellow',{y:258}],[17.587,'Bahasına','blue',{y:258,clip:'l1',clipAt:16.487,speed:.5}]]);
BO.peel(19.087,24.07,'Arzan',{slot:'l',crack:21.567,fall:22.717,wide:[21.867,'Xızmet múddeti']});
BO.card(20.167,22.1,'Sıpatlı','l1',{slot:'r',speed:.33});
BO.equal(19.787,22.0,21.567);
BO.side(27.45,[[24.907,'1×','yellow'],[25.367,'2×','blue','qárejet']]);
BO.checks(28.3,31.7,[[28.42,28.85,'Sapası'],[29.35,30.2,'Xızmet múddeti']]);
// 3. без замера
BO.over(34.47,[[31.98,'3-qátelik','yellow'],[33.02,'Ólshem','blue',{y:292,ruler:1,size:196}]]);
BO.card(36.2,37.98,'Oboy','oboy',{slot:'l'});BO.card(36.66,38.02,'Laminat','lam',{slot:'r'});
BO.wall(37.9,41.48,{over:38.83,under:39.66});
BO.title(41.85,43.17,'Shıǵın',{col:'red',y:221,clip:'mo2',clipAt:41.25});
BO.strip(43.65,46.4,'clk');
BO.title(44.3,47.77,'Waqıt',{y:158,h:184,size:158,drip:0,wipe:0});BO.title(45.82,47.77,'Qárejet',{col:'yellow',y:344,h:184,size:158,wipe:0});
BO.strike(47.02,47.77,158);BO.strike(47.16,47.77,348,{tilt:-36,seed:9});
BO.full(47.84,50.13,'mes');
// вывод и вопрос зрителю
BO.card(50.9,52.35,'Material','l1',{cross:51.72,speed:.6});
BO.full(53.0,54.6,'plan',{word:'Planirovka',at:53.46});
BO.title(56.66,58.2,'Qaysı biri?',{y:230,h:316,size:190});
BO.buckets(55.62,58.35,['Reje','Sapa','Ólshem'],{hop:[56.95,57.32,57.69]});
BO.buckets(59.74,61.1,['Reje','Sapa','Ólshem'],{step:.12,hop:[60.3,60.44,60.58]});
BO.profile(61,{nick:'nik.instagram',name:'Atı | Kásibi',avatar:null});
// субтитры: 1–2 слова, пусто там, где слово уже в титре; единица на конце это ключевая фраза на синем мазке
BO.captions([
[.23,'baslaǵan waqıtta'],[.9,'kópshilik'],[1.4,'jol qoyatuǵın'],[2.02,''],[4.9,'remonttı baslaw'],[5.3,'kópshilik'],[5.73,'remonttı baslap'],[6.87,'qanday material'],[7.53,'alıw kerek'],[8.27,'qaysı jumıstan'],[8.97,'baslaw kerek'],[9.8,'bilmey qaladı',1],[10.24,''],[10.37,'nátiyjede'],[10.9,'olar'],[11.85,''],[12.75,'kóplep ushıraydı'],[13.37,'hám remonttı'],[14,'óziniń'],[14.3,'oylaǵanınday'],[15.07,'bolıp shıqpaydı',1],[15.72,''],
[16.77,'materiallardı'],[17.4,'tek ǵana'],[17.72,''],[18.29,'qarap tańlaw'],[19.1,'arzan ónim'],[19.82,'bul sıpatlı'],[20.87,'ónim degeni'],[21.53,'emes',1],[21.9,'sıpatsız ónim'],[22.6,'kóp jıl'],[23.03,'xızmet'],[23.35,'etpewi múmkin',1],[24.1,'nátiyjede siz'],[24.97,''],[26.4,'májbúr bolasız',1],[27.2,''],[27.3,'hárbir ónimdi'],[27.97,'alǵanda'],[28.36,''],[29.03,'qansha xızmet'],[30.07,'etiwine'],[30.6,'qarap'],[30.97,'tańlap alıń',1],[31.6,''],
[33.55,'anıq bilmewińiz'],[34.45,''],[34.55,'mısalı ushın'],[35.03,'úyińizge'],[35.5,''],[37.13,'almaqshı bolsańız'],[37.97,'usı materiallardı'],[38.83,'artıqsha',1],[39.4,'yáki'],[39.67,'az muǵdarda',1],[40.43,'alıp qoysańız'],[41.33,'sizge artıqsha'],[41.85,''],[42.5,'alıp keledi',1],[43.16,''],[43.3,'nátiyjede siz'],[44.25,''],[45.43,'hám de'],[45.8,''],[46.6,'únemley almaysız',1],[47.74,''],[47.9,'sonlıqtan'],[48.53,'anıq ólshemlerdi'],[49.4,'bilip alıń',1],[49.98,''],
[50.27,'remontta'],[50.77,'materiallardı'],[51.3,'satıp almaymız'],[52.27,'al durıs',1],[53.05,''],[53.85,'islew kerek'],[54.42,''],[54.75,'siz remont'],[55.2,'waqıtında'],[55.6,'usı úsh'],[56.13,'qáteliktiń'],[56.62,''],[58.3,'kommentariyada',1],[58.83,'óz pikirińizdi'],[59.53,'jazıp ketiń',1],[60.8,'']]);
