"""Plantillas de texto: DMs por tipo de vínculo, grupos, comentarios, captions y traducciones para prompts."""

# ---------------------------------------------------------------- DMs 1 a 1  (A = r["a"], B = r["b"])
DM = {
"mejores_amigos": [
    [("A", "{b} NO SABÉS LO QUE ME PASÓ"), ("B", "qué hiciste ahora"), ("A", "me crucé a mi ex en {lugar}"), ("A", "con su nueva pareja"),
     ("A", "y yo con la ropa de dormir abajo del abrigo"), ("B", "{risa} no puede ser"), ("B", "te vio?"), ("A", "me saludó con la mano como si fuéramos compañeros de trabajo"),
     ("B", "esta noche vengo con helado. no se discute"), ("A", "te amo")],
    [("B", "estás despierto/a?"), ("A", "siempre"), ("B", "no puedo dormir, tengo la cabeza en mil cosas"), ("A", "¿el laburo?"),
     ("B", "todo un poco. siento que no avanzo"), ("A", "{b}, hace dos años no tenías ni dónde vivir y mirá ahora"), ("A", "avanzás. solo que no te ves desde afuera"),
     ("B", "por esto sos mi persona favorita"), ("A", "ya sé. mañana {comida}?"), ("B", "obvio")],
    [("A", "che el sábado es el cumple de mi vieja y me tenés que salvar"), ("B", "qué necesitás"), ("A", "que vengas y hagas de escudo humano cuando mi tía empiece con 'y el novio/a para cuándo'"),
     ("B", "{risa} cuenta conmigo, llevo vino"), ("A", "y no menciones lo de {interes}"), ("B", "lo de {interes} me lo llevo a la tumba")],
    [("B", "mirá esto"), ("B", "[link a un video de {famoso}]"), ("A", "{risa}{risa} ya lo vi 40 veces"), ("A", "sos igual"), ("B", "SOY IGUAL? te odio"), ("A", "te quiero ❤️")],
    [("A", "me dieron el trabajo"), ("B", "QUÉ"), ("B", "EN {empresa}???"), ("A", "sí!!!! empiezo el lunes"), ("B", "estoy llorando en el colectivo"),
     ("B", "esto se festeja, el viernes no hacés planes"), ("A", "ya sabía que ibas a decir eso")],
    [("B", "te puedo contar algo y no me juzgás"), ("A", "nunca te juzgué"), ("A", "bueno, a veces. pero en silencio"), ("B", "le volví a escribir"),
     ("A", "{b}..."), ("B", "YA SÉ"), ("A", "¿y qué te dijo?"), ("B", "que le gustaría verme"), ("A", "voy a ser tu chaperón/a"), ("B", "jamás")],
    [("A", "¿te acordás del viaje a {lejos}?"), ("B", "cuando perdimos el bus y dormimos en la estación"), ("A", "hoy encontré la foto"), ("A", "estábamos tan felices y tan sucios"),
     ("B", "volvamos"), ("A", "en serio?"), ("B", "en serio. el año que viene. lo prometo"), ("A", "lo anoto. no te podés echar atrás")],
    [("B", "necesito tu opinión honesta"), ("B", "me corto el flequillo?"), ("A", "no"), ("B", "ni lo pensaste"), ("A", "no necesito pensarlo. no. acordate de 2021"),
     ("B", "fue una etapa"), ("A", "fue un crimen")],
],
"amigos": [
    [("A", "che, ¿seguís con lo de {interes}?"), ("B", "sí! ahora más que nunca"), ("A", "un día de estos me sumo"), ("B", "dale, el finde hay algo en {lugar}"), ("A", "pasame la info")],
    [("B", "feliz cumple {a}!! 🎉 que la pases hermoso"), ("A", "graciasss!! te extraño, a ver cuándo nos vemos"), ("B", "esta semana sin falta"), ("A", "eso dijimos en marzo {risa}")],
    [("A", "¿tenés el número del plomero que me pasaste?"), ("B", "sí, pero no lo llames, me inundó la cocina"), ("A", "y por qué me lo recomendaste"), ("B", "en ese momento no lo sabía")],
    [("B", "viste lo de {famoso}?"), ("A", "no, qué pasó"), ("B", "{polemica}"), ("A", "nooo"), ("A", "bueno, era cuestión de tiempo"), ("B", "igual yo lo/la sigo bancando")],
    [("A", "el sábado hacemos {comida} en casa, venite"), ("B", "llevo algo?"), ("A", "hielo y buena onda"), ("B", "hielo tengo, buena onda veremos")],
    [("B", "¿me prestás tu {objeto}? lo devuelvo el lunes"), ("A", "el lunes de qué año"), ("B", "{risa} prometo"), ("A", "dale, pasá a buscarlo")],
],
"padre": [
    [("A", "Hijo/a, ¿comiste?"), ("B", "sí pa"), ("A", "¿Qué comiste?"), ("B", "{comida}"), ("A", "Eso no es comida. El domingo venís a casa."), ("B", "dale")],
    [("A", "Te mando un video que me pasaron en el grupo del club. Miralo que es importante."), ("B", "pa eso es falso"), ("A", "Lo dijo un médico."), ("B", "es un actor pa"), ("A", "Bueno pero cuidate igual.")],
    [("B", "pa se me prendió una luz naranja en el auto"), ("A", "¿Cuál?"), ("B", "una con forma de motorcito"), ("A", "No lo uses. Mañana lo llevo al taller de los Ponce."), ("B", "gracias 🙏"), ("A", "Para eso estoy.")],
    [("A", "Estoy orgulloso de vos. No te lo digo seguido pero lo estoy."), ("B", "pa me vas a hacer llorar"), ("A", "Bueno no llores que me pongo mal yo."), ("B", "te quiero")],
    [("A", "¿Cómo se hace para mandar la foto en este Keepsy?"), ("B", "apretás el más"), ("A", "¿Cuál más?"), ("B", "el de abajo"), ("A", "Ya la mandé creo"), ("B", "pa la publicaste para todo el mundo"), ("A", "Sacala.")],
],
"madre": [
    [("A", "Hija/o avisame cuando llegues"), ("B", "llegué ma"), ("A", "Bueno. ¿Abrigada/o?"), ("B", "sí"), ("A", "Mentira. Te conozco."), ("B", "{risa}")],
    [("A", "¿Quién es la persona que te comenta todas las fotos?"), ("B", "una amiga ma"), ("A", "Amiga dice."), ("B", "MA"), ("A", "Yo no dije nada.")],
    [("A", "Vi que estás conectada/o a las 3 de la mañana. Dormí."), ("B", "estaba trabajando"), ("A", "Trabajando en el celular. Seguro."), ("B", "😑"), ("A", "Te amo, dormí.")],
    [("B", "ma cómo era la receta de las milanesas de la abuela"), ("A", "Huevo, ajo, perejil, un chorrito de leche y pan rallado del bueno"), ("A", "Y el secreto es dejarlas una hora en la heladera"),
     ("B", "una hora?? tengo hambre ahora"), ("A", "Por eso no te salen como a la abuela.")],
    [("A", "Feliz cumpleaños a la persona más importante de mi vida 💕"), ("A", "Hoy hace {edad} años me cambiaste todo"), ("B", "ay ma 😭 gracias"), ("A", "¿Venís a cenar?"), ("B", "obvio")],
    [("A", "Tu hermano/a no me contesta. ¿Está bien?"), ("B", "sí ma, está trabajando"), ("A", "Decile que llame a su madre."), ("B", "ya le dije"), ("A", "Decile otra vez.")],
],
"hermanos": [
    [("A", "devolveme el buzo gris"), ("B", "qué buzo"), ("A", "el que tenés puesto en la historia de hace 5 minutos"), ("B", "ah ese buzo")],
    [("B", "ma está rara, sabés algo?"), ("A", "creo que es por lo del abuelo"), ("B", "la llamás vos o yo?"), ("A", "vos, a mí me corta"), ("B", "porque siempre le discutís"), ("A", "y vos siempre sos el/la favorito/a")],
    [("A", "regalo para papá, ponemos mitad y mitad?"), ("B", "dale. qué le compramos?"), ("A", "un {objeto}"), ("B", "el año pasado le regalamos eso"), ("A", "y lo usó?"), ("B", "no"), ("A", "entonces es como nuevo")],
    [("B", "te acordás cuando rompimos el jarrón y le echamos la culpa al perro"), ("A", "pobre {mascota}"), ("B", "lo confesamos algún día?"), ("A", "en el testamento")],
    [("A", "no me hables"), ("B", "qué hice"), ("A", "le contaste a mamá lo de {interes}"), ("B", "se me escapó!!"), ("A", "se te escapa todo"), ("B", "perdón. te invito {comida}"), ("A", "...dale")],
],
"casados": [
    [("A", "¿comprás pan a la vuelta?"), ("B", "sí. algo más?"), ("A", "leche, y ya que estás, la paciencia que me falta con tu madre"), ("B", "{risa} eso no venden"), ("A", "lo sé")],
    [("B", "hoy hace {anios} años que nos conocimos"), ("A", "ya sé. te tengo una sorpresa"), ("B", "qué?"), ("A", "si te digo no es sorpresa"), ("B", "es {comida}?"), ("A", "...es {comida}")],
    [("A", "estoy en el súper, el detergente de siempre no está"), ("B", "el que tiene tapa azul"), ("A", "hay 4 con tapa azul"), ("B", "el que no es el más caro"), ("A", "te amo pero no me ayudás")],
    [("B", "perdón por lo de anoche"), ("A", "yo también me puse pesado/a"), ("B", "cenamos tranquilos hoy?"), ("A", "sí. y sin celulares"), ("B", "trato hecho ❤️")],
    [("A", "¿quién deja la toalla mojada en la cama?"), ("B", "el fantasma de la casa"), ("A", "el fantasma tiene tu cepillo de dientes")],
],
"novios": [
    [("A", "te extraño"), ("B", "nos vimos hace 3 horas"), ("A", "y? te extraño igual"), ("B", "sos lo más cursi del mundo"), ("B", "yo también te extraño")],
    [("B", "¿vamos al recital de {famoso}?"), ("A", "las entradas salen un riñón"), ("B", "tengo dos riñones"), ("A", "{risa} dale, pagamos en cuotas")],
    [("A", "conocí a tu mamá y no me odió, eso es un logro"), ("B", "te ama, me dijo que sos más educado/a que yo"), ("A", "eso es fácil igual"), ("B", "ey")],
    [("B", "estás enojado/a?"), ("A", "no"), ("B", "ese 'no' es un sí"), ("A", "me dejaste en visto toda la tarde"), ("B", "estaba en reunión, perdón 🥺"), ("A", "bueno. traeme {comida} y te perdono")],
],
"ex_pareja": [
    [("A", "hola. te quedó un libro mío"), ("B", "lo tengo, cuándo lo pasás a buscar"), ("A", "dejalo en portería"), ("B", "ok"), ("B", "espero que estés bien"), ("A", "lo estoy")],
    [("B", "vi que te mudaste"), ("A", "sí"), ("B", "me alegro. siempre quisiste ese barrio"), ("A", "gracias. vos?"), ("B", "acá, igual que siempre"), ("A", "cuidate")],
    [("A", "por qué le pusiste like a una foto mía de 2022"), ("B", "fue sin querer"), ("A", "a las 2 de la mañana"), ("B", "estaba con el pulgar flojo"), ("A", "{risa} sos increíble")],
    [("B", "¿podemos hablar?"), ("A", "no hay nada que hablar {b}"), ("B", "solo quiero pedirte perdón"), ("A", "ok. te escucho"), ("B", "fui un/a idiota. no te merecías eso"), ("A", "gracias por decirlo. de verdad")],
],
"enemigos": [
    [("A", "vi lo que pusiste de mí"), ("B", "no puse nada de vos"), ("A", "'hay gente que no cambia más'. con una foto de {lugar}"), ("B", "si te sentís identificado/a es problema tuyo"), ("A", "sos patético/a"), ("B", "y vos seguís mirando mis historias")],
    [("B", "te pido que dejes de hablar de mí con {c}"), ("A", "no hablo de vos"), ("B", "me lo contó"), ("A", "entonces {c} es más chismoso/a que yo"), ("B", "ya no me sorprende nada de vos")],
    [("A", "la plata me la devolvés cuando quieras eh"), ("B", "ya te la devolví"), ("A", "en tus sueños"), ("B", "tengo la transferencia"), ("A", "mostrala"), ("B", "no te debo explicaciones")],
    [("B", "felicitaciones por lo de {empresa}"), ("A", "gracias. raro que me escribas"), ("B", "no te acostumbres"), ("A", "ni loco/a")],
],
"se_odian": [
    [("A", "no me escribas más"), ("B", "te escribo porque mamá me lo pidió"), ("A", "decile que no hace falta"), ("B", "decíselo vos, a mí no me usás de mensajero/a")],
    [("B", "qué lindo verte en el cumple, casi ni se notó que llegaste tarde"), ("A", "qué lindo verte a vos, casi ni se notó que no te invitaron"), ("B", "me invitaron"), ("A", "por lástima")],
    [("A", "{motivo}"), ("A", "¿te acordás o lo borraste también?"), ("B", "no voy a discutir esto por acá"), ("A", "nunca discutís nada. por eso estamos así")],
],
"rivales": [
    [("A", "buen partido el del sábado"), ("B", "el próximo no te salvás"), ("A", "eso dijiste la última vez"), ("B", "y la anterior gané yo"), ("A", "hace dos años"), ("B", "cuenta igual")],
    [("B", "vi tus números del mes"), ("A", "y?"), ("B", "nada. los míos son mejores"), ("A", "felicitaciones, te ganaste un premio: seguir siendo insoportable")],
],
"crush": [
    [("A", "holaa, perdón la hora"), ("A", "vi tu historia en {lugar}, es re lindo ese lugar"), ("B", "hola! sí, me encanta"), ("A", "algún día me tenés que llevar {risa}"), ("B", "jaja quizás"), ("A", "(es un sí?)"), ("B", "es un quizás 😅")],
    [("A", "te queda muy lindo el pelo así"), ("B", "ay gracias!"), ("A", "nada, quería decírtelo"), ("A", "bueno chau"), ("B", "chau {risa}")],
    [("A", "che, ¿vas a ir al cumple de {c}?"), ("B", "creo que sí, ¿vos?"), ("A", "si vas vos, sí"), ("A", "o sea, sí, voy a ir"), ("A", "o sea"), ("B", "{risa} nos vemos ahí")],
],
"amantes": [
    [("A", "borrá este chat después"), ("B", "siempre lo borro"), ("A", "el jueves puedo"), ("B", "mismo lugar?"), ("A", "sí. a las 7"), ("B", "no veo la hora")],
    [("B", "¿le dijiste algo?"), ("A", "no puedo todavía"), ("B", "dijiste lo mismo hace seis meses"), ("A", "es complicado, {b}"), ("B", "para mí también es complicado"), ("A", "dame tiempo")],
    [("A", "casi nos ven hoy"), ("B", "lo sé. se me paró el corazón"), ("A", "tenemos que tener más cuidado"), ("B", "o dejar de escondernos"), ("A", "...")],
],
"compañeros_trabajo": [
    [("A", "¿leíste el mail del jefe?"), ("B", "lo leí tres veces y sigo sin entender qué quiere"), ("A", "quiere que hagamos todo para ayer"), ("B", "como siempre")],
    [("B", "¿bajamos a almorzar?"), ("A", "en 10. termino esto"), ("B", "dijiste eso hace 40 minutos"), ("A", "bajo ya")],
    [("A", "me cubrís en la reunión de las 3? tengo turno con el médico"), ("B", "dale, ¿qué digo?"), ("A", "que estoy con un cliente"), ("B", "otra vez el cliente imaginario {risa}"), ("A", "es mi mejor cliente")],
    [("B", "escuché que van a reestructurar el área"), ("A", "¿quién te dijo?"), ("B", "radio pasillo"), ("A", "radio pasillo nunca falla"), ("B", "estoy actualizando el CV por las dudas")],
],
"jefe": [
    [("B", "Buen día {a}, ¿llegás a mandarme el informe hoy?"), ("A", "Buen día! Sí, a la tarde lo tenés"), ("B", "Perfecto, gracias"), ("A", "🙌")],
    [("A", "Hola {b}, ¿tenés 5 minutos? Quería hablar de mi sueldo"), ("B", "Hola. Esta semana estoy a full, ¿lo vemos el mes que viene?"), ("A", "Es lo mismo que me dijiste el mes pasado"), ("B", "Lo vemos, prometido")],
    [("B", "Excelente lo de ayer con el cliente. Así se trabaja."), ("A", "Muchas gracias! El equipo se lo merece"), ("B", "Vos también.")],
],
"abuela": [
    [("A", "Querida/o nieta/o cómo estás te mando un beso grande. Abuela"), ("B", "holaa abu! bien bien, vos?"), ("A", "Bien con la presión un poco alta. Cuándo venís a visitarme"),
     ("B", "el domingo!"), ("A", "Te hago ñoquis"), ("B", "te amo abu ❤️")],
    [("A", "VI TU FOTO ESTÁS MUY FLACA/O COMÉ"), ("B", "abu estoy igual que siempre"), ("A", "No me discutas")],
    [("A", "Cómo hago para ver la historia esa que subiste"), ("B", "tocás mi foto redondita arriba"), ("A", "Ya está la vi. Muy lindo el perro. De quién es"), ("B", "es mío abu, hace 2 años")],
],
"abuelo": [
    [("A", "Buen día. Vi el partido. Un desastre."), ("B", "jajaja sí abu, horrible"), ("A", "En mis tiempos se jugaba con el alma."), ("B", "ya sé abu"), ("A", "Venite el domingo que hay asado.")],
    [("A", "Te mando un artículo para que leas. Es sobre la economía."), ("B", "lo leo abu"), ("A", "Después me contás qué opinás. Sin mirar el celular.")],
],
"tio": [
    [("A", "¿Y? ¿Para cuándo el título?"), ("B", "estoy en eso tío"), ("A", "Yo a tu edad ya trabajaba y estudiaba"), ("B", "sí tío, siempre lo decís"), ("A", "Porque es verdad. Te quiero eh.")],
    [("B", "tío, tu auto está libre el sábado?"), ("A", "¿Para qué?"), ("B", "una salida"), ("A", "¿Con quién?"), ("B", "una salida, tío"), ("A", "Te lo presto si me lo devolvés con nafta.")],
],
"primos": [
    [("A", "primo/a estás en la fiesta de la tía?"), ("B", "sí estoy escondido/a en el patio"), ("A", "voy para allá, la tía Marta me quiere presentar a alguien"), ("B", "{risa} sálvese quien pueda")],
    [("B", "¿te acordás de los veranos en la casa de los abuelos?"), ("A", "las siestas obligatorias"), ("B", "y nosotros escapándonos a la pileta"), ("A", "volvería ya")],
],
"vecinos": [
    [("A", "Hola vecino/a, ¿puede bajar un poco la música? Son las 2 AM"), ("B", "Perdón! Ya la bajo"), ("A", "Gracias. Y por favor no taladre los domingos a las 8"), ("B", "Eso no fui yo")],
    [("B", "Hola! Me llegó un paquete tuyo, te lo guardo"), ("A", "Sos lo más, gracias!"), ("B", "De nada, pasá cuando quieras"), ("A", "Te dejo unas facturas de agradecimiento")],
    [("A", "¿Viste quién deja la bolsa de basura en el pasillo?"), ("B", "el del 4°B, seguro"), ("A", "siempre es el del 4°B"), ("B", "voy a armar un grupo del edificio")],
],
"suegra": [
    [("A", "Hola querida/o, ¿le recordás a mi hija/o que el domingo es el almuerzo?"), ("B", "sí, ya le dije"), ("A", "Y si podés traé el postre de la otra vez. El otro no me gustó tanto."), ("B", "dale 🙂")],
    [("A", "Te mando la receta del flan para que se lo hagas, que le encanta"), ("B", "gracias! lo intento"), ("A", "No le pongas tanta azúcar como la vez pasada"), ("B", "...ok")],
],
"mentor": [
    [("A", "Vi tu último trabajo. Está muy bien. Ya no me necesitás."), ("B", "siempre te voy a necesitar, sos mi referente"), ("A", "Exagerada/o. Pero gracias."), ("B", "te invito un café la semana que viene?"), ("A", "Dale.")],
    [("B", "me ofrecieron un puesto en {empresa}, qué hago?"), ("A", "¿Qué te dice el estómago?"), ("B", "que sí, pero me da miedo"), ("A", "Entonces es un sí. El miedo es la señal de que vale la pena.")],
],
"fan": [
    [("A", "{b} te amooo, sos mi inspiración ✨"), ("A", "desde que empezaste te sigo"), ("A", "algún día me contestás? 🥺")],
    [("A", "hola {b}! te escribo porque gracias a vos empecé con {interes}"), ("A", "nada, quería decirte gracias"), ("A", "no hace falta que contestes")],
    [("A", "{b} cuándo venís a {ciudad}??"), ("A", "te esperamos!!! 🙏🙏")],
],
"hater": [
    [("A", "sos un fraude {b}"), ("A", "todos lo saben"), ("A", "{polemica}"), ("A", "a ver si respondés a eso")],
],
}
DM["sospecha"] = DM["enemigos"][:1]

# DMs a mano entre famosos (usernames)
DM_FAMOSOS = [
    ("valeferraro", "tomasreyes.ok", [("A", "salieron las fotos"), ("B", "ya vi. mi celular explota"), ("A", "¿Lucía qué dijo?"), ("B", "nada. no me habla"),
        ("A", "¿desmentimos?"), ("B", "hablá con prensa del canal. por ahora silencio"), ("A", "ok"), ("A", "¿te arrepentís?"), ("B", "no sé qué siento, Vale")]),
    ("brunoplays", "ambarkim", [("A", "lindo el clip que hiciste de mí. 2 millones de views a mi costa"), ("B", "de nada, te hice relevante otra vez"),
        ("A", "¿vos seguís con lo del torneo? pasaron dos años"), ("B", "devolvé el premio y dejo de hablar"), ("A", "no hubo nada amañado y lo sabés"),
        ("B", "entonces mostrá los logs"), ("A", "sos imposible"), ("B", "nos vemos en La Isla 🙂")]),
    ("dante.ojeda", "abuela.norma", [("A", "Señora, mi abogado se va a comunicar con usted por lo que dijo de mí en su video."),
        ("B", "Querido, yo dije que tu masa estaba cruda. Y lo sostengo."), ("A", "Fue una metáfora sobre mi carrera."),
        ("B", "Si te queda el saco... Te mando un tupper de ñoquis para que comas algo rico. Bendiciones.")]),
    ("hernancastillo.periodista", "rmontenegro", [("A", "Señor Montenegro, tengo documentación nueva sobre la torre de Núñez. Le ofrezco derecho a réplica."),
        ("B", "Hable con mis abogados."), ("A", "Ya lo hice. Ellos me dijeron que hable con usted."), ("B", "Publique lo que quiera. Nos vemos en tribunales."),
        ("A", "Lo publico el domingo.")]),
    ("caminakamura", "martinkowalski.dev", [("A", "Martín, vi tu video del curso de trading. Tenemos que hablar."), ("B", "Cami te juro que es algo aparte de Pampa"),
        ("A", "Usaste el logo de Pampa en la miniatura."), ("B", "...el diseñador se confundió"), ("A", "Mañana 9 AM en mi oficina. Traé café.")]),
    ("renatasosa", "ivan.ivanov.dj", [("A", "escuché el remix. te odio porque está buenísimo"), ("B", "lo hice pensando en vos, para qué te miento"),
        ("A", "no empieces"), ("B", "venís a Berlín en marzo?"), ("A", "tengo gira"), ("B", "la gira pasa por Berlín, lo vi en tu web"), ("A", "...sos insoportable")]),
    ("abrilrossi.moda", "palomalombardi", [("A", "gracias por la nota en el portal ese. muy profesional de tu parte"),
        ("B", "yo no hablé con nadie, reina"), ("A", "citaron 'una fuente cercana a la influencer'"), ("B", "tengo mucha gente cercana, no es mi culpa ser querida"),
        ("A", "sos una víbora"), ("B", "y vos una percha con wifi 💋")]),
    ("fedehaddad", "brunoplays", [("A", "che el bit de la isla quedó tremendo, me escribió medio país"), ("B", "jajaja crack, el año que viene volvés sí o sí"),
        ("A", "solo si no me hacés dormir en la carpa con el que ronca"), ("B", "no prometo nada 😂")]),
    ("lichapaz10", "renatasosa", [("A", "hola renata, soy licha. me encantó el show en rosario 🔥"), ("A", "nada, eso"), ("A", "y que cantás hermoso")]),
    ("ezeweber.fit", "lichapaz10", [("A", "mañana 5 AM playa. sin excusas"), ("B", "jugué ayer hermano tengo las piernas muertas"), ("A", "por eso. regenerativo. 5 AM."), ("B", "te odio"), ("A", "ya sé. traé agua")]),
    ("gracemedina.oficial", "rmontenegro", [("B", "Concejala, ¿podemos tomar un café y conversar sobre el proyecto de la torre?"),
        ("A", "Puede presentar todo por mesa de entradas, como cualquier vecino."), ("B", "Le aseguro que es una oportunidad para La Plata."),
        ("A", "Le aseguro que voy a leer cada plano. Buenas tardes.")]),
    ("sasha.moreau", "ambarkim", [("A", "ya terminé el boceto del cosplay para la final 🎨"), ("B", "SASHA ES PERFECTO"), ("B", "cuánto te debo"), ("A", "una pizza y que ganen"), ("B", "trato")]),
]

# ---------------------------------------------------------------- grupos
GRUPO_FAMILIA = [
    ("abuela", "Buen día familia 🌻 Que Dios los bendiga"), ("x", "buen día abu!"), ("abuela", "El domingo almorzamos todos en casa. No acepto excusas."),
    ("x", "yo llevo el postre"), ("x", "yo no puedo, tengo un cumple 😬"), ("abuela", "Siempre lo mismo con vos"), ("x", "{risa}"),
    ("x", "¿alguien sabe si el tío viene?"), ("x", "viene, pero dijo que trae a la novia nueva"), ("x", "OTRA?"), ("abuela", "No se habla de eso en el grupo"),
    ("x", "[foto del perro durmiendo]"), ("x", "qué divino"), ("abuela", "¿Quién mandó esa foto? Ese perro come mejor que yo"),
    ("x", "feliz cumple primo!! 🎂"), ("x", "felicidades!!"), ("x", "gracias familia ❤️"), ("abuela", "Que cumplas muchos más. Llamame que no sé mandar audios"),
]
GRUPO_AMIGOS = [
    ("x", "bueno el viernes qué hacemos"), ("x", "{comida} en lo de alguien"), ("x", "en casa no, la última vez rompieron la mesa"), ("x", "eso fue un accidente"),
    ("x", "fue una coreografía de {cancion}"), ("x", "{risa}"), ("x", "en mi casa entonces, traigan hielo"), ("x", "llevo parlante"),
    ("x", "no lleves parlante por favor"), ("x", "el parlante es parte de mi personalidad"), ("x", "quién se acuerda de pagar lo del cumple de {nombre}?"),
    ("x", "yo te transferí"), ("x", "yo mañana sin falta"), ("x", "eso dijiste en agosto"), ("x", "[sticker de perro llorando]"),
]
GRUPO_TRABAJO = [
    ("x", "Buen día equipo, recuerden la reunión de las 10"), ("x", "👍"), ("x", "¿se puede pasar a las 11? tengo médico"), ("jefe", "Se mantiene a las 10, gracias"),
    ("x", "ok"), ("x", "¿alguien tiene el link?"), ("x", "está en el calendario"), ("x", "¿qué calendario?"), ("x", "dios mío"),
    ("jefe", "Gran trabajo con el lanzamiento, equipo. {producto} superó las expectativas."), ("x", "🎉🎉"), ("x", "¿eso significa bono?"), ("jefe", "Significa seguir así."),
    ("x", "hay facturas en la cocina!!"), ("x", "las de dulce de leche ya volaron"), ("x", "siempre el mismo"),
]
NOMBRES_GRUPO_AMIGOS = ["Los de siempre 🍻", "Fútbol martes ⚽", "Viaje Bariloche 2027 🏔️", "las chicas 💅", "los pibes", "Asado sagrado 🥩",
                        "Ex compañeros del cole", "Club de lectura 📚", "Banda de los jueves", "chisme central ☕", "PLAN FINDE", "Gym crew 💪"]

# ---------------------------------------------------------------- comentarios en posts (planificados)
COMENTARIOS = {
    "afecto": ["qué hermosa foto 😍", "te queda increíble", "quiero ir!!", "amo", "🔥🔥🔥", "la mejor ❤️", "qué lindo verte así de feliz", "cuándo me llevás",
               "esa luz 🤌", "me muero", "ídolo", "sos arte", "quiero ese día otra vez", "te extraño!!", "brillás ✨"],
    "familia": ["Qué orgullo 💕", "Hermosa/o como siempre. Te quiero", "Abrigate que hace frío", "Esa es mi sangre 💪", "Cuándo venís a casa?",
                "Muy lindo hijo/a. Mamá", "Qué grande estás", "Mandale saludos a todos"],
    "pareja": ["mi persona favorita ❤️", "qué suerte tengo", "esa foto la saqué yo eh", "te amo", "la mejor compañía"],
    "veneno": ["mmm ok", "qué filtro usaste?", "la ropa es prestada no?", "tanto para eso", "otra vez lo mismo", "no te sale ser humilde eh",
               "interesante… 🙂", "y la plata que me debés?", "qué casualidad, justo ahí", "bueno nada", "ajá"],
    "fan": ["TE AMOOO 😭😭", "reina", "ídolo absoluto", "contestame porfa 🥺", "sos lo más lindo de keepsy", "primera!!", "saludame en el vivo",
            "te sigo desde el día uno 🫶", "INMENSO/A"],
    "hater": ["sobrevalorado/a", "fraude", "qué vergüenza", "pagaste para esto?", "nadie te banca", "explicá lo otro primero"],
    "marca": ["¿precio?", "¿hacen envíos al interior?", "¿cuándo llega a Córdoba?", "lo compré y es lo más", "carísimo", "info por DM?",
              "el mío llegó roto", "lo necesito", "pasen promo 🙏", "atención al cliente no responde hace 3 días"],
}

# ---------------------------------------------------------------- captions por interés
CAPTIONS_GEN = ["un día más 🌿", "no hay nada como esto", "domingo así", "recuerdos que no se borran", "con lo justo y necesario",
                "volvería mil veces", "felicidad simple", "sin filtro (mentira)", "este lugar ❤️", "día perfecto", "modo avión",
                "en mi elemento", "cosas que me hacen bien", "plan improvisado, plan perfecto", "fin de semana largo 🙌"]

# ---------------------------------------------------------------- traducciones para prompts (es → en)
EN = {
    "pelo castaño corto": "short brown hair", "pelo negro largo y lacio": "long straight black hair", "pelo rubio ondulado": "wavy blonde hair",
    "pelo rizado castaño oscuro": "curly dark brown hair", "rapado": "buzz cut", "pelo pelirrojo con flequillo": "red hair with bangs",
    "pelo canoso corto": "short gray hair", "pelo teñido de rosa pastel": "pastel pink dyed hair", "rastas largas": "long dreadlocks",
    "melena castaña con reflejos": "shoulder-length brown hair with highlights", "pelo negro corto con fade": "short black hair with a fade",
    "calvo con barba tupida": "bald with a thick beard", "pelo platinado": "platinum blonde hair", "trenzas cosidas": "cornrow braids",
    "mullet castaño": "brown mullet", "rodete despeinado": "messy bun", "pelo azul eléctrico corto": "short electric blue hair",
    "pelo gris plateado largo": "long silver gray hair", "bob negro recto": "sleek black bob", "pelo castaño claro atado en cola": "light brown hair in a ponytail",
    "pelo blanco con permanente": "permed white hair", "pelo canoso recogido": "gray hair pulled back",
    "ojos marrones": "brown eyes", "ojos verdes": "green eyes", "ojos celestes": "light blue eyes", "ojos color miel": "hazel eyes",
    "ojos negros": "dark eyes", "ojos grises": "gray eyes",
    "piel muy clara con pecas": "very fair freckled skin", "piel clara": "fair skin", "piel trigueña": "light olive-tan skin",
    "piel morena": "brown skin", "piel oscura": "dark skin", "piel oliva": "olive skin",
    "delgado": "slim", "delgada": "slim", "delgade": "slim", "atlético": "athletic", "atlética": "athletic", "atlétique": "athletic",
    "robusto": "stocky", "robusta": "stocky", "de contextura media": "average build", "alto y flaco": "tall and lanky", "alta y flaca": "tall and lanky",
    "alte y flaque": "tall and lanky", "bajo y fornido": "short and sturdy", "baja y fornida": "short and sturdy", "con curvas": "curvy",
    "anteojos de marco grueso": "thick-framed glasses", "un piercing en la nariz": "a nose piercing", "tatuajes en el brazo": "arm tattoos",
    "una sonrisa con hoyuelos": "a dimpled smile", "una cicatriz en la ceja": "a small scar on the eyebrow", "lunar sobre el labio": "a beauty mark above the lip",
    "pecas marcadas": "prominent freckles", "barba candado": "a goatee", "aros grandes dorados": "large gold hoop earrings",
    "gorra de lana siempre puesta": "a knit beanie", "anteojos redondos finos": "thin round glasses", "un diente un poco torcido": "a slightly crooked tooth",
    "septum": "a septum piercing", "ojeras marcadas": "tired under-eye circles", "bigote prolijo": "a neat mustache", "uñas largas pintadas": "long painted nails",
    "nada en especial": "",
    "streetwear oversize": "oversized streetwear", "ropa deportiva": "athletic wear", "estilo minimalista en tonos neutros": "minimalist neutral-toned clothes",
    "camisas de lino": "linen shirt", "look vintage de feria americana": "thrifted vintage outfit", "traje formal": "formal suit",
    "ropa de trabajo manchada de pintura": "paint-stained work clothes", "estética dark total black": "all-black outfit",
    "colores vibrantes y estampados": "vibrant patterned clothes", "estilo preppy": "preppy outfit", "buzos de bandas de rock": "rock band hoodie",
    "look boho con accesorios": "boho outfit with jewelry", "uniforme de oficina": "office attire", "ropa técnica de montaña": "technical outdoor jacket",
}
GENERO_EN = {"m": "man", "f": "woman", "nb": "androgynous person"}

# escena (en inglés) + caption (es) por interés
ESCENA = {
    "fútbol": ("playing amateur five-a-side football on a floodlit synthetic pitch at night", ["el fulbito de los martes es sagrado ⚽", "golazo (el único del año)"]),
    "running": ("running along the Costanera at sunrise, sweaty, earbuds in", ["10k y el café de premio ☕", "correr para no pensar"]),
    "yoga": ("doing a yoga pose on a mat in a sunlit apartment full of plants", ["respirar", "namasté y a laburar"]),
    "crossfit": ("lifting a barbell in a gritty crossfit box, chalk dust in the air", ["PR nuevo 💪", "me duele hasta el alma"]),
    "escalada": ("climbing a rock wall in Cerro Catedral, harness and chalk bag", ["arriba se ve todo distinto", "las manos destruidas, el corazón lleno"]),
    "surf": ("carrying a surfboard on a beach in Mar del Plata, cold gray waves", ["el agua estaba a 14 grados y no me importa", "primera ola parada 🌊"]),
    "skate": ("skateboarding at an urban skatepark at golden hour, mid-trick", ["me caí 40 veces para esta foto", "skate or die"]),
    "ciclismo": ("riding a road bike on a mountain road in Córdoba hills", ["120 km y un alfajor", "las sierras desde la bici"]),
    "pádel": ("playing padel on a glass court, mid-swing", ["el pádel nos une", "perdimos pero con estilo"]),
    "tenis": ("on a clay tennis court holding a racket, orange dust on shoes", ["polvo de ladrillo en el alma", "el revés todavía no sale"]),
    "básquet": ("shooting a basketball at an outdoor court in a city plaza", ["triple sobre la hora", "básquet en la plaza como a los 15"]),
    "ajedrez": ("playing chess in a café with a wooden board, deep in thought", ["jaque mate en 23 movimientos", "partida eterna en el bar"]),
    "fotografía analógica": ("holding a vintage film camera on a cobblestone street in San Telmo", ["rollo nuevo, paciencia nueva 📷", "35mm"]),
    "cine de autor": ("sitting in an old art-house cinema with red velvet seats", ["salí de la sala sin poder hablar", "cine de los jueves"]),
    "anime": ("in a bedroom full of anime posters and figurines, cozy lighting", ["maratón de anime y cero arrepentimiento", "mi lugar feliz"]),
    "k-pop": ("at a k-pop dance cover rehearsal in a mirrored studio", ["ensayando para la cover 💜", "stan forever"]),
    "trap argentino": ("in the crowd at a trap concert, phone lights, purple stage lights", ["qué noche 🔥", "perdí la voz"]),
    "rock nacional": ("at a rock concert in a small club, sweaty crowd, band on stage", ["el rock no murió", "pogo hasta la muerte"]),
    "jazz": ("in a dim jazz bar with a live trio, glass of whisky on the table", ["jazz y whisky, martes perfecto", "improvisar es vivir"]),
    "tango": ("dancing tango in a crowded milonga, warm lamp light", ["milonga hasta las 4", "un tango más y me voy"]),
    "cumbia": ("dancing at a cumbia party in a neighborhood club, colorful lights", ["la cumbia no se discute", "bailamos hasta que prendieron las luces"]),
    "techno": ("in a dark warehouse techno rave, strobe lights, fog", ["4 AM y recién empieza", "bpm > problemas"]),
    "cocina vegana": ("plating a colorful vegan bowl in a home kitchen, top view", ["vegano y rico, sí se puede 🌱", "receta en comentarios"]),
    "asado": ("tending an Argentine parrilla with chorizos and beef, smoke and embers", ["el asado no se mira, se respeta 🥩", "domingo de fuego"]),
    "pastelería": ("decorating a layered cake in a flour-dusted kitchen", ["tres horas para esto y se lo comieron en 5 minutos", "pastelería terapia"]),
    "café de especialidad": ("holding a latte art cappuccino in a minimalist specialty coffee shop", ["el flat white perfecto existe ☕", "mi segunda casa"]),
    "vino natural": ("toasting with natural wine at a rustic wine bar, candlelight", ["salud 🍷", "vino de autor y buena charla"]),
    "cerveza artesanal": ("at a craft brewery with a flight of beers on a wooden board", ["IPA > todo", "after office necesario"]),
    "mixología": ("making a cocktail behind a bar with smoke and citrus peel", ["nuevo trago de la casa 🍸", "shaken, not stirred"]),
    "videojuegos": ("gaming setup with RGB lights, controller in hand, dark room", ["una partida más y me duermo (mentira)", "GG"]),
    "retrogaming": ("playing an old CRT TV console in a retro room", ["la infancia en cartucho", "soplá el cartucho"]),
    "esports": ("at an esports arena with a big screen and cheering crowd", ["qué final 😱", "GG WP"]),
    "Minecraft": ("showing a huge Minecraft build on a monitor, proud smile", ["300 horas en este castillo", "minecraft es arte"]),
    "rol de mesa": ("around a table playing tabletop RPG with dice and maps", ["el dragón ganó otra vez 🐉", "sesión de rol de 6 horas"]),
    "programación": ("coding late at night with two monitors and a mate gourd", ["funcionó a la primera (sospechoso)", "deploy un viernes, qué podría salir mal"]),
    "IA": ("at a tech meetup presenting on a screen about AI", ["la charla salió bien!!", "el futuro ya llegó"]),
    "cripto": ("looking at crypto charts on a laptop with a nervous face", ["HODL", "ayer era millonario/a"]),
    "finanzas personales": ("at a desk with a notebook full of budget tables and a calculator", ["mi Excel es más ordenado que mi vida", "ahorrar es un acto de amor propio"]),
    "jardinería": ("kneeling in a backyard vegetable garden with tomatoes", ["primeros tomates de la temporada 🍅", "manos en la tierra"]),
    "plantas": ("in a small apartment jungle full of monsteras and pothos", ["mis hijas verdes 🌿", "compré otra planta, no me juzguen"]),
    "gatos": ("on a couch with a cat sleeping on their lap", ["el gato manda", "no me puedo levantar, tengo gato encima"]),
    "perros": ("at a park playing with a happy dog", ["mi mejor amigo 🐶", "paseo de domingo"]),
    "astrología": ("at a desk with a birth chart drawing and candles", ["mercurio retrógrado otra vez", "obvio que soy así, mirá mi carta"]),
    "tarot": ("holding tarot cards fanned out on a velvet cloth", ["la carta del día", "las cartas no mienten"]),
    "meditación": ("meditating cross-legged in a quiet room at dawn", ["silencio", "5 minutos de paz"]),
    "lectura": ("reading a book in a window seat with tea, rainy day", ["no me hablen, estoy en el capítulo 20", "libros > personas"]),
    "poesía": ("at an open mic poetry reading in a small bar", ["leí en voz alta y no me morí", "versos de un martes"]),
    "escritura": ("writing in a notebook at a café table", ["capítulo 3 terminado", "escribir para entender"]),
    "moda vintage": ("posing in a vintage outfit in front of a colorful wall", ["outfit de feria americana, $3000 total", "lo viejo es lo nuevo"]),
    "thrifting": ("browsing racks at a crowded second-hand clothing fair", ["el botín de hoy 🛍️", "reciclar es lo más"]),
    "tatuajes": ("showing a fresh tattoo wrapped in film", ["tatuaje nuevo 🖤", "otro más y paro (mentira)"]),
    "maquillaje": ("close-up with bold artistic makeup, ring light reflections", ["look de hoy 💄", "tutorial pronto"]),
    "skincare": ("bathroom mirror selfie with a face mask on", ["skincare de domingo", "piel de bebé (no)"]),
    "arquitectura": ("looking up at a modernist building in Buenos Aires", ["Kavanagh, siempre", "mirar para arriba"]),
    "diseño gráfico": ("at a desk with a drawing tablet and color swatches", ["nuevo proyecto 🎨", "kerning, mi enemigo"]),
    "ilustración": ("sketching in a sketchbook with ink pens, close up of hands", ["boceto del día", "dibujar es respirar"]),
    "viajes": ("with a backpack at a mountain viewpoint in Patagonia", ["la Patagonia me rompió el alma", "kilómetro cero"]),
    "camping": ("by a campfire next to a tent by a lake at dusk", ["sin señal y feliz", "fogón y guitarra"]),
    "astronomía": ("with a telescope under a starry sky in the countryside", ["la Vía Láctea a ojo desnudo ✨", "somos polvo de estrellas"]),
    "historia": ("visiting an old colonial building museum", ["cada piedra tiene una historia", "museo de domingo"]),
    "política": ("at a crowded street demonstration with flags", ["acá estamos", "la calle habla"]),
    "memes": ("laughing at their phone on a bus", ["no puedo con los memes de hoy", "me reí en el colectivo y me miraron raro"]),
    "true crime": ("on a couch with headphones listening to a podcast, moody lamp", ["no puedo dormir después de este caso", "nuevo episodio y yo así"]),
    "podcasts": ("recording a podcast with two microphones in a small studio", ["episodio nuevo 🎙️", "grabamos tres horas, salen 40 minutos"]),
    "teatro": ("on stage at a small independent theater under spotlight", ["función de estreno 🎭", "aplausos que curan"]),
    "stand-up": ("holding a microphone at a comedy club open mic, brick wall behind", ["se rieron! (algunos)", "open mic de los lunes"]),
    "vinilos": ("flipping through vinyl records at a record store", ["botín de vinilos", "el sonido del vinilo es otra cosa"]),
    "Fórmula 1": ("watching a Formula 1 race on TV with friends, screaming", ["qué carrera", "Colapinto 🏎️"]),
    "autos clásicos": ("next to a restored 1970s Ford Falcon, shiny chrome", ["10 años restaurándolo", "el Falcon no se vende"]),
    "pesca": ("fishing at dawn on the Paraná river, mist on the water", ["dorado de 8 kilos 🎣", "paz total"]),
    "bricolaje": ("in a workshop building a wooden shelf with tools", ["lo hice yo 🔨", "tutorial de YouTube: 1, yo: 0"]),
    "voluntariado": ("serving food at a community soup kitchen with volunteers", ["hoy alimentamos a 200 personas 🙏", "dar es recibir"]),
    "reciclaje": ("sorting recyclables with eco bags in a community center", ["basura cero, de a poco", "cada botella cuenta"]),
}
# rubro → estilo de publicidad (para Ming-Image-0.2-Design)
AD_ESTILO = {
    "fintech": "sleek fintech ad, glossy black metal card floating, neon gradient background, bold sans-serif headline",
    "supermercados": "bright supermarket promo flyer, fresh produce, big red discount badge, cheerful sky-blue branding",
    "inmobiliaria": "luxury real estate billboard, glass tower at sunset, elegant serif headline, gold accents",
    "restaurante": "moody food photography poster, dark background, fire and embers, elegant minimal typography",
    "suplementos": "aggressive fitness supplement ad, protein tub with splash, dramatic lighting, bold condensed type",
    "moda": "editorial fashion campaign poster, model in urban setting, film grain, minimal logo",
    "esports": "esports team announcement graphic, purple and black neon, jersey mockup, glitch typography",
    "software factory": "clean tech recruitment poster, isometric laptop illustration, mate gourd, friendly typography",
    "club de fútbol": "football club kit launch poster, stadium lights, jersey hero shot, heritage crest",
    "cafetería de especialidad": "cozy specialty coffee ad, latte art, warm wood, hand-lettered typography",
    "lácteos": "nostalgic dairy product ad, jar of dulce de leche on a farm table, warm retro colors",
    "app de delivery": "dynamic delivery app ad, scooter with lightning bolt, yellow and black, motion lines",
    "sello discográfico": "concert tour poster, singer silhouette under stage lights, date list typography",
    "canal de TV y streaming": "TV series key art poster, dramatic cast composition, title treatment, season number",
    "vivero": "botanical shop ad, lush monstera plants, pastel background, soft hand-drawn typography",
    "salud": "clean healthcare ad, friendly doctor, white and teal, trust-inspiring layout",
    "educación": "school enrollment poster, kids in uniforms smiling, bright primary colors",
    "aerolínea low cost": "low cost airline promo, plane over Andes mountains, huge price tag typography, orange branding",
    "bodega": "premium wine label-style ad, Malbec bottle against Andes at dusk, gold foil typography",
    "estudio de videojuegos": "video game key art, noir pampas landscape, lone detective silhouette, retro title",
    "taller mecánico": "old-school garage flyer, vintage car, wrench icons, hand-painted sign typography",
    "cosmética": "minimal skincare ad, glass serum bottle with water droplets, pastel pink, soft shadows",
}

# ---------------------------------------------------------------- contenido sin personas (posts y stories)
# memes: (escena original, texto arriba, texto abajo) — formatos propios, no plantillas conocidas
MEMES = [
    ("a dog staring blankly at a laptop", "YO A LAS 9 AM", "LEYENDO EL MAIL DE \"URGENTE\""),
    ("a cat sitting inside an empty cardboard box looking smug", "GASTÉ 40 LUCAS EN UNA CAMA PARA EL GATO", "EL GATO:"),
    ("a man in a suit sweating while looking at two doors", "PAGAR LA TARJETA", "COMPRAR ENTRADAS PARA EL RECITAL"),
    ("a pigeon wearing tiny sunglasses on a Buenos Aires sidewalk", "CUANDO SALE EL SOL EN JULIO", "Y TE CREÉS EN IBIZA"),
    ("a thermos and mate gourd on a desk next to a crashed computer", "EL SERVIDOR SE CAYÓ", "EL MATE SIGUE EN PIE"),
    ("a very tired raccoon lying face down on a couch", "LUNES", "OTRA VEZ"),
    ("a bus packed with people at night in the rain", "\"LLEGO EN 5\"", "EL 5:"),
    ("a grill with only one tiny sausage", "EL ASADO QUE PROMETISTE", "EL ASADO QUE HICISTE"),
    ("a goat standing on top of a car", "YO EXPLICANDO", "ALGO QUE APRENDÍ AYER EN TIKTOK"),
    ("a calendar with every day crossed out in red", "\"ESTE MES AHORRO\"", "DÍA 3:"),
    ("a capybara relaxing in a hot spring with an orange on its head", "YO CUANDO CANCELAN EL PLAN", "QUE NO QUERÍA HACER"),
    ("a mountain of dirty dishes in a tiny kitchen sink", "\"DESPUÉS LO LAVO\"", "DESPUÉS:"),
    ("a duck wearing a little office tie at a desk", "HOME OFFICE", "EXPECTATIVA VS REALIDAD"),
    ("a broken umbrella turned inside out on a windy street", "EL PRONÓSTICO: 10% DE LLUVIA", "YO:"),
    ("a small dog holding a huge stick through a narrow door", "YO INTENTANDO", "ENTRAR AL 2027 CON TODOS MIS PROBLEMAS"),
    ("an empty wallet with a single coin", "COBRÉ AYER", "HOY:"),
    ("a seal smiling on a rock", "CUANDO EL PROFE DICE", "\"LA CLASE QUE VIENE NO HAY CLASE\""),
    ("a phone screen with 99+ unread messages from a family group chat", "EL GRUPO DE LA FAMILIA", "A LAS 7 AM UN DOMINGO"),
]
TEXTO_POST = ["lunes otra vez", "mate y nada más", "hoy no", "buen finde", "sin filtro", "gracias por todo", "modo avión", "nueva etapa"]  # cortas: Ming deforma las frases largas en castellano
# (prompt en inglés, captions)
COMIDA = [("a stack of medialunas and a café con leche on a marble café table", ["desayuno de campeones ☕", "medialunas > todo"]),
          ("a pizza from a classic Buenos Aires pizzeria, thick mozzarella, fainá on top", ["pizza de molde, religión", "muzza y fainá 🍕"]),
          ("homemade empanadas fresh out of the oven on a tray", ["empanadas de la abuela", "salteñas vs tucumanas, debatan"]),
          ("a choripán with chimichurri on a paper napkin at a street stand", ["choripán de cancha 🔥", "el mejor almuerzo"]),
          ("a bowl of ice cream with dulce de leche granizado and chocolate", ["helado en invierno, sí", "kilo de helado para mí solo"]),
          ("a plate of milanesa napolitana with fries", ["mila napo, lo que se merece un viernes", "ñam"]),
          ("a tray of facturas: bolas de fraile, vigilantes, cañoncitos", ["facturas para el mate 🧉", "domingo de facturas"]),
          ("an alfajor cut in half showing the dulce de leche filling", ["el alfajor perfecto existe", "ranking de alfajores en comentarios"]),
          ("a homemade ñoquis plate with tuco on the 29th, money under the plate", ["ñoquis del 29 💸", "que no falte"]),
          ("a messy brunch table with avocado toast, juice and coffee", ["brunch con las chicas", "sábado lento"])]
LUGAR = [("the Obelisco on Avenida 9 de Julio at blue hour, traffic light trails", ["la ciudad de noche ✨", "BA 💙"]),
         ("colorful houses of Caminito in La Boca on a sunny day", ["turistear en tu propia ciudad", "colores"]),
         ("a quiet cobblestone street in San Telmo with old lamps after rain", ["después de la lluvia", "San Telmo siempre"]),
         ("Perito Moreno glacier with turquoise water", ["no hay palabras", "El Calafate ❄️"]),
         ("the hills of Quebrada de Humahuaca with colorful layers", ["los colores del norte", "Jujuy te amo"]),
         ("a rambla in Mar del Plata with gray waves and seagulls", ["el mar en invierno", "la Feliz 🌊"]),
         ("Lake Nahuel Huapi with snowy mountains, Bariloche", ["vista de hoy 🏔️", "sur"]),
         ("vineyards in Mendoza with the Andes behind at sunset", ["Mendoza y su vino 🍷", "atardecer en la viña"]),
         ("a sunset over the Río de la Plata from the Costanera", ["atardecer del río", "nada mejor que esto"]),
         ("a typical Buenos Aires neighborhood corner with a jacaranda tree in bloom", ["temporada de jacarandás 💜", "mi barrio"]),
         ("an old bar notable with wooden tables and checkered floor", ["bar notable", "un cortado y a pensar"]),
         ("a window view of rainy city rooftops with a cup of tea on the sill", ["día de lluvia", "no salgo ni loco"])]
MASCOTA = [("a golden retriever puppy sleeping on a couch", ["no me dejó levantarme", "mi bebé 🐶"]),
           ("an orange cat stretched across a laptop keyboard", ["no puedo trabajar, tengo gato encima", "el jefe"]),
           ("a mixed-breed street dog with a bandana sitting proudly", ["adoptado hace un año 💛", "adopten, no compren"]),
           ("a black cat with yellow eyes peeking from a plant pot", ["me rompió la maceta y lo amo", "🖤"]),
           ("a french bulldog wearing a tiny sweater on a winter walk", ["frío pero con estilo", "paseo de las 8"])]
# objetos por interés (en inglés) para flat lays / fotos de producto
OBJETOS = {"fotografía analógica": "a vintage 35mm film camera with rolls of film", "vinilos": "a stack of vinyl records and a turntable",
           "lectura": "a pile of paperback books with a cup of tea and reading glasses", "café de especialidad": "a pour-over coffee setup with a scale and a bag of beans",
           "videojuegos": "a game controller, headset and energy drink on a desk", "retrogaming": "old game cartridges and a retro console",
           "plantas": "small potted succulents and cacti on a windowsill", "skincare": "skincare bottles and serums on a bathroom shelf",
           "maquillaje": "makeup palettes and brushes on a vanity", "tatuajes": "tattoo machine, ink caps and flash sheets",
           "rol de mesa": "colorful polyhedral dice on a fantasy map", "ajedrez": "a wooden chess board mid-game, close-up",
           "programación": "a mechanical keyboard and a mate gourd next to a monitor with code", "running": "running shoes, a smartwatch and a race bib",
           "ciclismo": "a road bike leaning against a café wall", "vino natural": "natural wine bottles with handwritten labels",
           "cerveza artesanal": "craft beer cans with colorful labels", "ilustración": "ink pens, watercolors and a sketchbook",
           "moda vintage": "a rack of vintage clothes and leather boots", "pastelería": "freshly baked cookies cooling on a rack",
           "jardinería": "a basket of freshly picked tomatoes and herbs", "autos clásicos": "a chrome steering wheel and dashboard of a 1970s car"}

# ---------------------------------------------------------------- apariencia v2 (pesos aprox. Argentina; todo en inglés para el prompt)
# ascendencia: peso, pieles posibles (con pesos), colores de pelo posibles (con pesos), rasgo de la cara típico
ASCENDENCIA = {
    "Italian-Argentine": (30, {"fair": 4, "light beige": 5, "medium tan": 2}, {"dark brown": 5, "brown": 4, "black": 2, "light brown": 1}),
    "Spanish-Argentine": (24, {"fair": 4, "light beige": 5, "medium tan": 2}, {"dark brown": 5, "brown": 4, "black": 2, "light brown": 1, "auburn": 0.3}),
    "mestizo Argentine (criollo)": (22, {"light beige": 2, "medium tan": 5, "light brown": 4, "brown": 1}, {"black": 6, "dark brown": 4}),
    "German or Central European-Argentine": (5, {"very fair": 3, "fair": 4}, {"blonde": 3, "light brown": 3, "brown": 2, "red": 0.6}),
    "Lebanese or Syrian-Argentine": (3, {"light beige": 3, "medium tan": 4}, {"black": 5, "dark brown": 4}),
    "Ashkenazi Jewish-Argentine": (3, {"fair": 4, "light beige": 3}, {"dark brown": 4, "brown": 3, "black": 1, "auburn": 0.6}),
    "Irish or British-Argentine": (1.5, {"very fair": 4, "fair": 3}, {"red": 2, "light brown": 3, "blonde": 2, "brown": 2}),
    "Paraguayan or Bolivian-Argentine": (6, {"medium tan": 3, "light brown": 5, "brown": 3}, {"black": 9, "dark brown": 2}),
    "Peruvian-Argentine": (2, {"medium tan": 3, "light brown": 5, "brown": 2}, {"black": 9, "dark brown": 2}),
    "Korean or Japanese-Argentine": (1, {"fair": 3, "light beige": 4}, {"black": 9, "dark brown": 2}),
    "Afro-Argentine or Afro-Uruguayan": (0.5, {"brown": 4, "dark brown": 4}, {"black": 9}),
    "Mapuche or Qom descent": (1, {"light brown": 4, "brown": 4}, {"black": 9}),
}
PIEL_TXT = {"very fair": "very fair skin", "fair": "fair skin", "light beige": "light beige skin", "medium tan": "medium tan skin",
            "light brown": "light brown skin", "brown": "warm brown skin", "dark brown": "dark brown skin"}
OJOS_V2 = {"brown": 45, "dark brown": 20, "hazel": 14, "green": 8, "light blue": 7, "gray": 3, "honey": 3}
CARA = {"forma": ["oval face", "round face", "square jaw", "long narrow face", "heart-shaped face", "soft rounded jaw", "angular face", "wide cheekbones"],
        "nariz": ["straight nose", "aquiline nose", "small upturned nose", "wide nose", "slightly crooked nose", "prominent Roman nose", "button nose", "long thin nose"],
        "cejas": ["thick dark eyebrows", "thin arched eyebrows", "bushy eyebrows", "straight eyebrows", "light sparse eyebrows", "natural full eyebrows"],
        "ojos": ["deep-set eyes", "almond-shaped eyes", "wide-set eyes", "hooded eyes", "large round eyes", "narrow eyes", "slightly droopy eyes"],
        "boca": ["thin lips", "full lips", "wide mouth", "small mouth", "a slight overbite", "a gap in the front teeth"]}
# largo/estilo de pelo por género (peso)
PELO_M = {"short {c} hair": 20, "short {c} hair with a side part": 10, "{c} hair with a fade": 10, "messy medium-length {c} hair": 6, "curly short {c} hair": 7,
          "buzz cut": 5, "receding {c} hairline": 6, "slicked back {c} hair": 4, "shoulder-length {c} hair": 3, "{c} hair in a small man bun": 2,
          "balding with short sides": 4, "wavy {c} hair": 6, "{c} mullet": 1.5, "long {c} hair": 1.5}
PELO_F = {"long straight {c} hair": 16, "long wavy {c} hair": 14, "shoulder-length {c} hair": 12, "{c} hair in a ponytail": 9, "{c} bob cut": 6,
          "curly {c} hair": 7, "{c} hair in a messy bun": 7, "{c} hair with curtain bangs": 5, "short pixie {c} hair": 2, "{c} hair with blonde highlights": 7,
          "{c} hair in a braid": 3, "long layered {c} hair": 6}
PELO_RARO = {"pastel pink dyed hair": 0.5, "short bleached hair": 0.6, "dreadlocks": 0.3, "dyed copper-red hair": 0.8, "blue-tipped hair": 0.3}
BARBA = {"": 58, "light stubble": 14, "short trimmed beard": 12, "full beard": 7, "goatee": 3, "mustache and stubble": 2, "thick mustache": 1.5, "patchy beard": 2.5}
DISTINTIVO_V2 = {"": 40, "glasses with thin metal frames": 7, "thick-framed glasses": 5, "round glasses": 3, "freckles across the nose": 4,
                 "a small mole on the cheek": 4, "dimples": 4, "laugh lines": 3, "a small nose stud": 2, "small stud earrings": 4,
                 "a few visible tattoos on the forearm": 3, "a faint scar on the chin": 0.8, "slightly crooked teeth": 2, "braces": 1,
                 "a wristwatch": 3, "a thin necklace": 3, "a septum ring": 0.5, "rosy cheeks": 3, "sun-tanned skin": 3}
SOLO_F_DIST = {"small stud earrings", "a thin necklace", "rosy cheeks"}
EXPRESION = ["gentle smile", "wide genuine smile", "neutral relaxed expression", "slight smirk", "laughing with eyes half closed", "thoughtful look",
             "closed-mouth smile", "raised eyebrow", "shy smile", "serious but friendly look", "squinting in the sun", "mid-word, talking"]
# ropa por edad aproximada (descripciones concretas: prenda + color, para variar)
COLORES = ["navy", "black", "white", "cream", "olive green", "burgundy", "mustard yellow", "sky blue", "charcoal gray", "beige", "rust orange",
           "forest green", "lavender", "red", "denim blue", "brown", "teal", "pale pink", "heather gray", "camel"]
ARRIBA_M = ["t-shirt", "polo shirt", "button-up shirt", "flannel shirt", "hoodie", "crewneck sweater", "denim jacket", "bomber jacket",
            "football jersey", "linen shirt", "puffer vest over a t-shirt", "knit cardigan", "blazer over a t-shirt", "track jacket", "work shirt"]
ARRIBA_F = ["t-shirt", "blouse", "knit sweater", "crop top", "button-up shirt", "hoodie", "cardigan", "denim jacket", "leather jacket",
            "sundress", "tank top", "turtleneck", "oversized shirt", "blazer", "floral dress", "sports top", "trench coat"]
ABAJO = ["jeans", "black jeans", "chinos", "cargo pants", "shorts", "joggers", "wide-leg trousers", "dress pants", "leggings", "a midi skirt", "corduroy pants"]
CALZADO = ["white sneakers", "running shoes", "leather boots", "loafers", "canvas sneakers", "sandals", "chunky sneakers", "dress shoes", "hiking boots", "Converse-style sneakers"]
FONDO_PERFIL = ["a brick wall", "a leafy park", "a café interior", "a sunny balcony with plants", "a living room bookshelf", "a beach at sunset",
                "a city street", "a plain wall", "a kitchen", "an office", "a mountain trail", "a car interior", "a plaza with trees", "a bar terrace at night",
                "a garden", "a rooftop", "a train window", "a backyard with a grill", "a classroom", "a gym", "a stadium stand", "a library", "a riverside",
                "a wooden cabin", "a market stall", "a concert crowd", "a snowy street"]
LUZ = ["soft overcast light", "warm golden hour light", "harsh midday sun", "indoor lamp light", "window light", "flash photo at night", "cloudy daylight", "neon light at night"]

# ---------------------------------------------------------------- álbumes de viaje (lugar base en inglés, título, acciones del grupo)
VIAJES = [
    ("a lakeside wooden pier at Lago Gutiérrez near Bariloche, snowy peaks and pine forest", "Bariloche 🏔️", ["sitting on the pier with their feet dangling", "jumping off the pier into the cold lake", "toasting with mate by the shore", "walking along the shore in a line"]),
    ("a rustic rented cabin deck with a parrilla grill in the Córdoba hills (Sierras), dry grass and stone", "Sierras de Córdoba", ["grilling meat at the parrilla", "playing cards on the wooden deck table", "lying on the grass looking at the sky", "posing on the deck stairs"]),
    ("a wide sandy beach in Mar de las Pampas with dunes and a beach umbrella, cloudy sky", "Mar de las Pampas 🌊", ["playing beach volleyball", "sitting under the umbrella eating sandwiches", "running toward the waves", "taking a group selfie with the sea behind"]),
    ("the colorful Cerro de los Siete Colores in Purmamarca, Jujuy, with an adobe village", "Norte 2026", ["hiking up a dirt trail", "posing with ponchos at a craft market", "sitting on a rock looking at the view", "eating empanadas at a small adobe restaurant"]),
    ("a winery courtyard in Mendoza with vineyard rows and the Andes behind", "Mendoza vinos 🍷", ["doing a wine tasting at a wooden barrel table", "biking between vineyard rows", "toasting with glasses of Malbec", "laughing at a long lunch table"]),
    ("a mountain campsite by a turquoise river in El Chaltén with Mount Fitz Roy behind", "El Chaltén ⛺", ["setting up tents", "cooking on a camping stove", "hiking with big backpacks", "warming up around a small fire at dusk"]),
    ("the boardwalk at Iguazú Falls with huge waterfalls and mist", "Cataratas 💦", ["getting soaked in the mist at the railing", "posing in rain ponchos", "walking along the metal walkway", "watching a coati near the path"]),
    ("a quinta (country house) with a swimming pool and a big tree in the Buenos Aires province countryside", "Quinta de amigos", ["jumping into the pool", "playing truco at an outdoor table", "lying on inflatables in the pool", "doing an asado under the tree"]),
    ("a cobblestone street in Colonia del Sacramento, Uruguay, with old houses and bougainvillea", "Colonia 🇺🇾", ["walking down the cobblestone street", "eating chivitos at a sidewalk table", "posing next to an old car", "watching the sunset by the river wall"]),
    ("a snowy ski slope at Cerro Catedral with chairlifts", "Esquí 2026 ⛷️", ["posing with skis and goggles", "having a snowball fight", "riding the chairlift", "drinking hot chocolate at the mountain hut"]),
    ("a small fishing town harbor in Puerto Madryn with colorful boats", "Madryn 🐋", ["looking at whales from a boat", "eating seafood at the pier", "walking along the coastal path", "taking photos of sea lions"]),
    ("a music festival field at night with a big lit stage and crowd", "Festival 🎶", ["jumping in the crowd", "posing with glitter on their faces", "sitting on the grass between shows", "singing with arms around each other"]),
]
VISTAS = ["wide shot from a few meters away", "close-up group selfie taken by one of them at arm's length", "candid shot from behind and to the side",
          "low-angle shot", "shot from slightly above", "photo taken by a stranger, everyone looking at the camera", "candid moment, nobody looking at the camera",
          "medium shot from the left side", "photo through a window or doorway", "candid mid-laugh shot, slightly tilted"]
VIAJES_TEEN = [
    ("the snowy base of Cerro Catedral in Bariloche with a crowd of students in matching graduation-trip jackets", "Viaje de egresados ❄️", ["throwing snowballs", "posing in matching group jackets", "dancing at a disco with lights", "eating chocolate at a café on the main street"]),
    ("a quinta (country house) with a swimming pool and a big tree in the Buenos Aires province countryside", "Cumple en la quinta 🎉", ["jumping into the pool", "dancing with a speaker", "eating pizza by the pool", "taking selfies on the grass"]),
    ("a music festival field at night with a big lit stage and crowd", "Festival 🎶", ["jumping in the crowd", "posing with glitter on their faces", "sitting on the grass between shows", "singing with arms around each other"]),
    ("a wide sandy beach in Pinamar with dunes and a beach umbrella, sunny sky", "Pinamar 🌊", ["playing beach volleyball", "lying on towels in the sun", "running toward the waves", "eating ice cream on the boardwalk"]),
    ("a school courtyard in Buenos Aires with a mural, decorated for the last day of classes (UPD)", "Último día de clases 🎓", ["spraying each other with foam", "posing in school uniforms signed with markers", "hugging in a group", "sitting on the courtyard steps"]),
]

# ---------------------------------------------------------------- chats de adolescentes (tono de su edad, sin contenido adulto)
DM_TEEN = {
    "amigos": [
        [("A", "che hiciste la tarea de {materia}"), ("B", "qué tarea"), ("A", "la de {materia} pa mañana"), ("B", "nooo me olvidé"), ("A", "pasame la tuya {risa}"), ("B", "ni la empecé"), ("A", "somos un desastre")],
        [("A", "viste el partido"), ("B", "no me hables, un robo"), ("A", "el árbitro estaba ciego"), ("B", "mañana lo hablamos en el recreo")],
        [("A", "te paso el link del juego"), ("B", "dale, pasalo"), ("A", "jugamos a las 9?"), ("B", "9 y media, ceno antes"), ("A", "ok no llegues tarde {risa}")],
        [("A", "mirá este meme {risa}"), ("B", "JAJAJAJA"), ("A", "es literal el profe de {materia}"), ("B", "no puedo, lo guardo")],
        [("A", "vas a la juntada del sábado?"), ("B", "si me dejan sí"), ("A", "decile a tu vieja que es en lo de {c}"), ("B", "le pregunto, te aviso")],
        [("A", "pasame los apuntes de {materia} porfa"), ("B", "están en el drive"), ("A", "sos lo más"), ("B", "me debés una")],
    ],
    "mejores_amigos": [
        [("A", "{b} NO SABÉS LO QUE PASÓ"), ("B", "contame"), ("A", "me saludó {c} en el pasillo"), ("B", "NOOO"), ("A", "me puse rojísimo"), ("B", "sos terrible {risa}")],
        [("A", "estás?"), ("B", "sí qué pasó"), ("A", "tuve un día horrible"), ("B", "llamame"), ("A", "ya te llamo, gracias por existir")],
        [("A", "mañana prueba de {materia}, ayudame"), ("B", "vení a casa a las 5"), ("A", "llevo mate"), ("B", "yo hago algo de comer"), ("A", "te amo")],
        [("A", "me peleé con {c}"), ("B", "qué pasó"), ("A", "dijo algo de mí en el grupo"), ("B", "no le hagas caso, mañana lo vemos"), ("A", "gracias, sos mi persona favorita")],
        [("A", "te mando mi playlist nueva"), ("B", "dale"), ("A", "es toda de {cancion}"), ("B", "es la única que escuchás {risa}")],
    ],
    "novios": [
        [("A", "buen día ☀️"), ("B", "buen día!"), ("A", "nos vemos a la salida?"), ("B", "sí, te espero en la puerta"), ("A", "dale")],
        [("A", "estás en el cole?"), ("B", "sí, último módulo"), ("A", "salgo y te llamo"), ("B", "ok, besito")],
        [("A", "qué lindo ayer"), ("B", "sí, lo pasé genial"), ("A", "repetimos el finde?"), ("B", "si mi mamá me deja")],
    ],
    "crush": [
        [("A", "hola, perdón, sos de {materia} con el profe de la mañana?"), ("B", "hola! sí, por qué?"), ("A", "nada, quería preguntarte algo de la tarea"), ("B", "dale, decime")],
        [("A", "me gustó tu historia"), ("B", "gracias! la saqué ayer"), ("A", "dónde era?"), ("B", "en {lugar}")],
    ],
    "hermanos": [
        [("A", "devolveme el cargador"), ("B", "cuál"), ("A", "el blanco, el que tenés en tu cuarto"), ("B", "ah ese, ya te lo llevo"), ("A", "hace una hora que lo pido")],
        [("A", "mamá dice que bajes a cenar"), ("B", "ya voy"), ("A", "dijo hace 10 minutos"), ("B", "ya voy {risa}")],
        [("A", "me prestás plata?"), ("B", "cuánto"), ("A", "500"), ("B", "para qué"), ("A", "para el kiosco"), ("B", "toma")],
    ],
    "padre": [
        [("A", "Hijo/a, ¿a qué hora volvés?"), ("B", "a las 11 pa"), ("A", "Avisame cuando salgas"), ("B", "dale"), ("A", "Cuidate")],
        [("A", "¿Cómo te fue en la prueba?"), ("B", "más o menos"), ("A", "¿Estudiaste?"), ("B", "un poco"), ("A", "El sábado estudiamos juntos")],
        [("A", "Te dejé plata para el almuerzo"), ("B", "gracias pa"), ("A", "No te la gastes toda en el kiosco"), ("B", "no prometo nada")],
    ],
    "madre": [
        [("A", "Hijo/a, avisame cuando llegues"), ("B", "llegué ma"), ("A", "¿Comiste algo?"), ("B", "sí"), ("A", "¿Qué comiste?"), ("B", "ma, comí")],
        [("A", "¿Ya hiciste la tarea?"), ("B", "ahora la hago"), ("A", "Eso dijiste hace dos horas"), ("B", "ya voy {risa}")],
        [("A", "Mañana hay reunión de padres, ¿hay algo que tenga que saber?"), ("B", "no"), ("A", "¿Seguro?"), ("B", "...seguro")],
    ],
}
GRUPO_TEEN = [
    ("x", "chicos alguien hizo la tarea de {materia}"), ("x", "no"), ("x", "yo la copié ayer {risa}"), ("x", "pasala"), ("x", "es del grupo anterior, no me acuerdo cuál es"),
    ("x", "mañana hay prueba?"), ("x", "NO"), ("x", "sí, de {materia}"), ("x", "me quiero morir"), ("x", "estudiemos juntos en la plaza"), ("x", "dale a las 4"),
    ("x", "mandé un sticker de perro"), ("x", "[sticker de perro llorando]"), ("x", "el finde juntada en lo de alguien?"), ("x", "en mi casa no, mi vieja me mata"),
    ("x", "en la plaza entonces"), ("x", "llevo el parlante"), ("x", "yo llevo {comida}"), ("x", "ok buenísimo"), ("x", "avisen cuando lleguen"),
]
NOMBRES_GRUPO_TEEN = ["4to B 📚", "los del fondo", "egresados 2026 🎓", "fútbol del recreo ⚽", "las chicas 💅", "los pibes", "trabajo de {materia}", "quinta del sábado 🎉"]
MATERIAS = ["matemática", "lengua", "historia", "biología", "inglés", "física", "geografía", "educación física", "química"]
