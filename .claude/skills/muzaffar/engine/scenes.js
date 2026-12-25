/* ДЕМО: все приёмы стиля BOYAW за 30 с. Замени на свои сцены. Без съёмки вместо человека серая фигура, вместо клипов серые места.
   Время в секундах, a появление, b исчезновение. Живой пример целого ролика: etalon/scenes.js в папке скилла. */
BO.config({dur:30});                                         // длина ролика: речь + 3,3 с на концовку
BO.swoosh(3.1);BO.swoosh(12);BO.swoosh(25.4);                // лента между частями, склейку в видео ставь на эту же секунду

// крючок: слово валиком, второе слово закрашивает первое, внизу вёдра
BO.over(3.1,[[.1,'Remont','blue'],[1.5,'3 qátelik','yellow']]);
BO.buckets(1.7,3.2,3);
// часть 1: карточки-образцы с вопросами
BO.over(5.2,[[3.3,'1-qátelik','yellow'],[4.1,'Rejesiz','blue',{y:292}]]);
BO.card(5.3,8,'Material',null,{slot:'l',mark:[[5.6,'?'],[7.2,'?','red']],gray:7.2});
BO.card(5.9,8,'Jumıs',null,{slot:'r',mark:[[6.2,'?'],[7.2,'?','red']],gray:7.2});
BO.title(6.6,8,'Shıǵın',{col:'red'});
// дёшево не значит хорошо
BO.peel(8.2,11.8,'Arzan',{slot:'l',crack:9.4,wide:[9.8,'Xızmet múddeti'],fall:10.5});
BO.card(8.7,9.9,'Sıpatlı',null,{slot:'r'});BO.equal(8.6,9.9,9.4);
BO.side(11.8,[[8.4,'1×','yellow'],[9.2,'2×','blue','qárejet']]);
// часть 2: замер и количество краски, список
BO.title(12.2,14,'Ólshem',{ruler:1,size:196});
BO.wall(12.6,16.4,{over:13.6,under:14.6});
BO.checks(16.6,19,[[16.8,17.2,'Sapası'],[17.5,18,'Xızmet múddeti']]);
BO.title(16.8,18.8,'Waqıt',{y:158,h:184,size:158,drip:0});BO.title(17.3,18.8,'Qárejet',{col:'yellow',y:344,h:184,size:158});
BO.strike(18,18.8,158);BO.strike(18.15,18.8,348,{tilt:-36,seed:9});
// видео на весь экран и главный вопрос
BO.full(19.4,21.4,null,{word:'Planirovka'});
BO.title(22,24.4,'Qaysı biri?',{y:230,size:190});
BO.buckets(21.7,25.2,['Reje','Sapa','Ólshem'],{hop:[23,23.4,23.8]});
// концовка: ник, имя и фото (web/ava.png) спроси у пользователя
BO.profile(26.5,{nick:'nik.instagram',name:'Atı | Kásibi',avatar:null});

BO.captions([[.3,'baslaǵan waqıtta'],[1,''],[3.4,''],[5.3,'qanday material'],[6.2,'qaysı jumıstan'],[7.2,'bilmey qaladı',1],[8,''],[8.3,'arzan ónim'],[9.4,'sıpatsız',1],[10.4,''],[12.7,'anıq ólshem'],[13.6,'artıqsha',1],[14.6,'az muǵdarda',1],[16.3,''],[21.8,'usı úsh qáteliktiń'],[23,'qaysı biri'],[24.4,'sizde boldı?',1],[25.3,'']]);
