#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Erzeugt build/sprache-en.json und build/sprache-pt.json.

Hier steht jeder deutsche Satz genau einmal, daneben die beiden
Übersetzungen. Das ist die Quelle — die JSON-Dateien sind nur das
Ergebnis. Wer einen Satz ändert, ändert ihn hier und lässt das Skript
noch einmal laufen.

Ton: Das Deutsche duzt. Englisch benutzt deshalb durchgehend
Zusammenziehungen (don't, you're) statt der steifen Langform, und
Portugiesisch die Du-Form des europäischen Portugiesisch. Wo das
Portugiesische ein Geschlecht erzwingen würde, ist der Satz so
umgestellt, dass keines nötig ist — die Seite spricht Frauen wie
Männer an.
"""
import json, os, re

ROOT = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# Texte aus den Vorlagen: (deutsch, englisch, portugiesisch)
# ---------------------------------------------------------------------------
TEXTE = [
    # --- Navigation -------------------------------------------------------
    ('>Für wen<', '>Who it’s for<', '>Para quem<'),
    ('>Ablauf<', '>How it works<', '>Como funciona<'),
    ('>Über mich<', '>About me<', '>Sobre mim<'),
    ('>Stimmen<', '>Voices<', '>Testemunhos<'),
    ('>Finanzcoaching<', '>Financial coaching<', '>Coaching financeiro<'),
    ('>Kontakt<', '>Contact<', '>Contacto<'),
    ('>Retreats<', '>Retreats<', '>Retiros<'),

    # --- Hero -------------------------------------------------------------
    ('Life &amp; Business Coaching — Düsseldorf und online',
     'Life &amp; business coaching — Düsseldorf and online',
     'Life &amp; Business Coaching — Düsseldorf e online'),
    ('Authentisch leben,<br><em>klar handeln.</em>',
     'Live authentically,<br><em>act with clarity.</em>',
     'Viver com autenticidade,<br><em>agir com clareza.</em>'),
    ('Ein geschützter Raum, in dem du dich verstanden, gesehen und getragen fühlst — und in dem du genau die Person sein darfst, die du bist.',
     'A sheltered space where you feel understood, seen and held — and where you can be exactly who you are.',
     'Um espaço protegido, com compreensão, escuta e amparo — onde podes ser exatamente quem és.'),
    ('Kostenloses Erstgespräch', 'Free first conversation', 'Primeira conversa gratuita'),
    ('So arbeite ich', 'How I work', 'Como trabalho'),
    ('</b> aus {{anzahl}} Google-Rezensionen',
     '</b> from {{anzahl}} Google reviews',
     '</b> de {{anzahl}} avaliações no Google'),

    # --- Für wen ----------------------------------------------------------
    ('Für wen ich da bin', 'Who I’m here for', 'Para quem estou aqui'),
    ('Ich arbeite mit Menschen, die mehr wollen.',
     'I work with people who want more.',
     'Trabalho com pessoas que querem mais.'),
    ('Mehr Sinn, mehr inneres Gleichgewicht, mehr Selbstverbindung. Nicht ein bestimmtes Geschlecht, nicht ein bestimmtes Alter, nicht eine bestimmte Lebenslage — was zählt, ist, dass du reden kannst, ohne dich zu erklären und ohne verurteilt zu werden.',
     'More meaning, more inner balance, more connection with yourself. Not a particular gender, not a particular age, not a particular stage of life — what matters is that you can talk without explaining yourself and without being judged.',
     'Mais sentido, mais equilíbrio interior, mais ligação contigo. Não um determinado género, não uma determinada idade, não uma determinada fase da vida — o que conta é poderes falar sem te justificares e sem julgamentos.'),
    ('Das ist die Rückmeldung, die ich am häufigsten bekomme: dass man sich bei mir fallen lassen darf und erzählen kann, was wirklich ist. Viele kommen wieder — weil sie spüren, dass sie sich dabei selbst näherkommen.',
     'That’s what I hear most often: that with me people can let their guard down and say what’s really going on. Many come back — because they feel they’re getting closer to themselves.',
     'É o que mais me dizem: que comigo é possível baixar a guarda e dizer o que se passa de verdade. Muitos voltam — porque sentem que assim se aproximam de si próprios.'),
    ('Wie das aussieht, wenn wir zusammenarbeiten, steht hier.',
     'Here’s what working together actually looks like.',
     'Explico aqui em baixo como é trabalharmos juntos.'),

    # --- Coaching ---------------------------------------------------------
    ('Ein Raum, in dem du nicht funktionieren musst.',
     'A space where you don’t have to hold it together.',
     'Um espaço onde não tens de funcionar.'),
    ('Im Gespräch schauen wir gemeinsam auf das, was gerade wirklich in dir vorgeht. Nicht auf das, was du anderen erzählst, wenn sie fragen, wie es dir geht — sondern auf das, was darunter liegt.',
     'When we talk, we look together at what’s really going on inside you. Not at what you tell other people when they ask how you are — but at what sits underneath.',
     'Quando falamos, olhamos juntos para o que se passa de facto dentro de ti. Não para aquilo que dizes aos outros quando perguntam como estás — mas para o que está por baixo.'),
    ('Du gewinnst Klarheit über deine Situation, über die Muster, die sich wiederholen, und über deine nächsten Schritte — privat wie beruflich. Ich halte einen geschützten Raum, in dem du ehrlich sein darfst, auch dir selbst gegenüber. Ich dränge dich zu nichts; das Tempo bestimmst du.',
     'You gain clarity about your situation, about the patterns that keep repeating, and about your next steps — in your private life and at work. I hold a sheltered space where you can be honest — with me and with yourself. I won’t push you anywhere; you set the pace.',
     'Ganhas clareza sobre a tua situação, sobre os padrões que se repetem e sobre os próximos passos — na vida pessoal e na profissional. Crio um espaço protegido onde há lugar para a verdade — também para a que costumas guardar de ti. Não te empurro para nada; o ritmo é teu.'),
    ('Ein Wochenende heraus aus dem Alltag, in kleiner Gruppe. Kein Programm, das abgearbeitet wird, sondern Zeit, Stille und ein Rahmen, in dem sich etwas lösen darf.',
     'A weekend away from everyday life, in a small group. Not a programme to work through, but time, quiet and room for something to loosen.',
     'Um fim de semana longe do quotidiano, em pequeno grupo. Não um programa a cumprir, mas tempo, silêncio e espaço para algo se soltar.'),
    ('>Wochenende · kleine Gruppe · ', '>Weekend · small group · ', '>Fim de semana · pequeno grupo · '),
    ('>Termine</a>', '>Dates</a>', '>Datas</a>'),
    ('Körperarbeit mit hnc', 'Bodywork with hnc', 'Trabalho corporal com hnc'),
    ('Nicht jeder Mensch ist über Worte erreichbar. Für alle, bei denen der Weg über den Körper führt, arbeite ich zusätzlich mit',
     'Not everyone can be reached through words. For those whose way in is through the body, I also work with',
     'Nem toda a gente se deixa alcançar pelas palavras. Para quem o caminho passa pelo corpo, trabalho também com'),
    ('— manuell, mit dem Nervensystem, in der Arbeitsweise vergleichbar mit Physiotherapie oder Osteopathie.',
     '— hands-on work with the nervous system, close in approach to physiotherapy or osteopathy.',
     '— trabalho manual com o sistema nervoso, com uma abordagem próxima da fisioterapia ou da osteopatia.'),
    ('>Einzelsitzung · {{preise.hnc_dauer}} · vor Ort · ',
     '>Single session · {{preise.hnc_dauer}} · in person · ',
     '>Sessão individual · {{preise.hnc_dauer}} · presencial · '),
    ('Coaching ersetzt keine ärztliche oder psychotherapeutische Behandlung und stellt keine Diagnosen.',
     'Coaching is not a substitute for medical or psychotherapeutic treatment, and it doesn’t diagnose.',
     'O coaching não substitui tratamento médico ou psicoterapêutico e não faz diagnósticos.'),

    # --- Ablauf -----------------------------------------------------------
    ('Wie eine Sitzung abläuft', 'How a session goes', 'Como decorre uma sessão'),
    ('Du musst nichts vorbereiten.', 'You don’t have to prepare anything.', 'Não precisas de preparar nada.'),
    ('Die meisten wissen vor dem ersten Termin gar nicht so genau, was auf sie zukommt. Deshalb hier vorab, wie es bei mir läuft.',
     'Most people don’t quite know what to expect before the first appointment. So here’s how it works with me.',
     'A maioria não sabe bem o que a espera antes da primeira sessão. Por isso, fica aqui como funciona comigo.'),
    ('Am Anfang steht ein kostenloses Erstgespräch, dreißig Minuten, telefonisch oder online. Darin erzählst du mir, worum es geht, und wir schauen gemeinsam, was du brauchst. Daraus stellen wir dann ein Paket zusammen — meistens mehrere Sitzungen über einen Zeitraum, weil sich in einem einzelnen Termin selten etwas wirklich verändert. Wie viele es werden, entscheiden wir zusammen.',
     'It begins with a free first conversation, thirty minutes, by phone or online. You tell me what it’s about and we look together at what you need. From there we put a package together — usually several sessions spread over time, because a single appointment rarely shifts much. We decide together how many that will be.',
     'Começa com uma primeira conversa gratuita, de trinta minutos, por telefone ou online. Contas-me do que se trata e vemos juntos do que precisas. A partir daí montamos um pacote — normalmente várias sessões ao longo de algum tempo, porque numa única sessão raramente muda alguma coisa a sério. Decidimos em conjunto quantas serão.'),
    ('Wir sehen uns in meinen Räumen in Düsseldorf, wo du in Ruhe ankommen kannst — oder online, wenn dir das lieber ist oder der Weg zu weit wäre. Was du mir erzählst, bleibt zwischen uns. Und zwischen den Terminen bin ich erreichbar, falls etwas hochkommt, das nicht bis zum nächsten Mal warten kann.',
     'We meet at my practice in Düsseldorf, where you can arrive and settle without rushing — or online, if you prefer that or the journey would be too far. What you tell me stays between us. And between appointments I’m reachable, in case something surfaces that can’t wait until next time.',
     'Encontramo-nos no meu espaço em Düsseldorf, onde podes chegar com calma — ou online, se preferires ou se a distância for grande. O que me contas fica entre nós. E entre as sessões estou disponível, caso surja algo que não possa esperar pela próxima.'),

    # --- Pakete -----------------------------------------------------------
    ('>Pakete<', '>Packages<', '>Pacotes<'),
    ('Was so ein Weg kostet.', 'What this kind of work costs.', 'Quanto custa este caminho.'),
    ('Welches Paket zu dir passt, entscheiden wir nach dem Erstgespräch gemeinsam. Damit du vorher weißt, worauf du dich einlässt, steht hier alles offen.',
     'We decide together which package suits you, after that first conversation. So you know what you’re getting into, it’s all set out here.',
     'Decidimos juntos qual o pacote que te serve, depois da primeira conversa. Para saberes de antemão no que te envolves, está tudo aqui à vista.'),

    # --- Über mich --------------------------------------------------------
    ('Wem du das erzählst', 'Who you’d be telling', 'A quem vais contar'),
    ('Ich bin Coach geworden.', 'I became a coach.', 'Tornei-me coach.'),
    ('Nach einer erfolgreichen Karriere in der Wirtschaft und der Mitgründung mehrerer Unternehmen (Fokus Immobilien) habe ich mich bewusst für einen neuen Weg entschieden — einen Weg, der aus tiefstem Herzen kommt.',
     'After a successful career in business and co-founding several companies in real estate, I deliberately chose a different path — one that comes from the heart.',
     'Depois de uma carreira bem-sucedida no mundo empresarial e da cofundação de várias empresas na área do imobiliário, escolhi conscientemente um caminho diferente — um caminho que vem do coração.'),
    ('Ich wollte meinen beruflichen Lebensinhalt nicht nur über monetären Erfolg definieren. Ich wollte etwas beitragen, das sich sinnvoll und wertvoll anfühlt. Für mich ist das die Arbeit mit Menschen.',
     'I didn’t want my working life to be defined by financial success alone. I wanted to contribute something that feels meaningful and worth doing. For me, that’s working with people.',
     'Não queria que a minha vida profissional se definisse apenas pelo sucesso financeiro. Queria contribuir com algo que fizesse sentido e valesse a pena. Para mim, isso é o trabalho com pessoas.'),
    ('Diese Entscheidung war keine strategische — sie war eine Herzensentscheidung. Heute begleite ich Menschen, die sich nach echter Veränderung sehnen, die ein klares, zukunftsorientiertes Ziel haben und bereit sind, ihren Weg mit neuer Klarheit, Tiefe und Selbstvertrauen zu gehen.',
     'That wasn’t a strategic decision — it came from the heart. Today I accompany people who long for real change, who have a clear goal in front of them and are ready to walk their path with new clarity, depth and confidence.',
     'Não foi uma decisão estratégica — foi uma decisão do coração. Hoje acompanho pessoas que anseiam por uma mudança verdadeira, que têm um objetivo claro à sua frente e estão prontas para seguir o seu caminho com nova clareza, profundidade e confiança.'),
    ('Als zertifizierter Life &amp; Business Coach verbinde ich fundiertes Wissen mit einem feinen Gespür für das, was zwischen den Zeilen liegt. In meiner Arbeit werde ich oft als „Emotionsöffnerin" beschrieben — als jemand, der in einem geschützten Raum echte Gefühle sichtbar macht, Klarheit schafft und liebevoll Halt gibt.',
     'As a certified life &amp; business coach I bring together solid training and a fine ear for what sits between the lines. People often describe me as someone who helps emotions surface — someone who makes real feelings visible in a sheltered space, creates clarity and offers warm, steady support.',
     'Como Life &amp; Business Coach certificada, junto formação sólida a um ouvido fino para o que fica nas entrelinhas. Descrevem-me muitas vezes como alguém que ajuda as emoções a vir ao de cima — alguém que, num espaço protegido, torna visíveis os sentimentos verdadeiros, cria clareza e dá um apoio firme e carinhoso.'),
    ('Ich arbeite mit Menschen, die mehr wollen — mehr Sinn, mehr inneres Gleichgewicht, mehr Selbstverbindung. Ob es um private Themen oder berufliche Entwicklung geht: Mein Coaching ist ein Raum, in dem du dich verstanden, gesehen und getragen fühlst.',
     'I work with people who want more — more meaning, more inner balance, more connection with themselves. Whether it’s something private or your professional development: my coaching is a space where you feel understood, seen and held.',
     'Trabalho com pessoas que querem mais — mais sentido, mais equilíbrio interior, mais ligação consigo mesmas. Quer se trate de um tema pessoal ou do desenvolvimento profissional: o meu coaching é um espaço com compreensão, escuta e amparo.'),
    ('Mit Herz, Feingefühl und einem Blick für das Wesentliche begleite ich dich auf deinem Weg in deine Zukunft.',
     'With heart, sensitivity and an eye for what matters, I’ll walk with you into your future.',
     'Com coração, sensibilidade e um olhar para o essencial, acompanho-te no teu caminho para o futuro.'),
    ('Zertifizierte Life &amp; Business Coach', 'Certified life &amp; business coach', 'Life &amp; Business Coach certificada'),
    ('hnc-Anwenderin — human neuro cybrainetics', 'hnc practitioner — human neuro cybrainetics', 'Praticante de hnc — human neuro cybrainetics'),
    ('Sitzungen auf Deutsch, Portugiesisch und Englisch',
     'Sessions in German, Portuguese and English',
     'Sessões em alemão, português e inglês'),
    ('Düsseldorf — Sitzungen vor Ort und online',
     'Düsseldorf — sessions in person and online',
     'Düsseldorf — sessões presenciais e online'),

    # --- Zitat, Stimmen ---------------------------------------------------
    ('Du bist kein Tropfen im Ozean. Du bist ein ganzer Ozean in einem Tropfen.',
     'You are not a drop in the ocean. You are the entire ocean in a drop.',
     'Não és uma gota no oceano. És o oceano inteiro numa gota.'),
    ('Was Menschen danach sagen', 'What people say afterwards', 'O que as pessoas dizem depois'),
    ('<blockquote class="leadquote">„{{stimmen.gross.zitat}}"</blockquote>',
     '<blockquote class="leadquote">“{{stimmen.gross.zitat}}”</blockquote>',
     '<blockquote class="leadquote">«{{stimmen.gross.zitat}}»</blockquote>'),
    ('</b> aus {{anzahl}} Rezensionen · ', '</b> from {{anzahl}} reviews · ', '</b> de {{anzahl}} avaliações · '),
    ('alle auf Google lesen', 'read them all on Google', 'ler todas no Google'),

    # --- Retreats ---------------------------------------------------------
    ('Ein Wochenende, das nachwirkt.', 'A weekend that stays with you.', 'Um fim de semana que fica.'),
    ('Ein paar Tage heraus aus dem Alltag, in kleiner Gruppe. Kein Programm, das abgearbeitet wird, sondern Zeit, Stille und ein Rahmen, in dem sich etwas lösen darf.',
     'A few days away from everyday life, in a small group. Not a programme to work through, but time, quiet and room for something to loosen.',
     'Alguns dias longe do quotidiano, em pequeno grupo. Não um programa a cumprir, mas tempo, silêncio e espaço para algo se soltar.'),
    ('Auf die Liste setzen lassen', 'Put me on the list', 'Quero entrar na lista'),
    ('>Auf die Liste</a>', '>Join the list</a>', '>Entrar na lista</a>'),

    # --- Finanzblock Startseite -------------------------------------------
    ('>Außerdem<', '>One more thing<', '>Mais uma coisa<'),
    ('Meine Jahre in der Wirtschaft und der Aufbau mehrerer Unternehmen mit Fokus Immobilien — dieser Teil meines Weges ist nicht verschwunden. Für alle, die diese Seite ihres Lebens endlich selbst in die Hand nehmen möchten, biete ich ein eigenes Format an. Ich verkaufe nichts und empfehle keine Produkte. Ich sorge dafür, dass du verstehst, was du tust, und dass du dranbleibst.',
     'My years in business and building several real-estate companies — that part of my path hasn’t gone anywhere. For anyone who finally wants to take this side of their life into their own hands, I offer a separate format. I sell nothing and recommend no products. What I do is make sure you understand what you’re doing, and that you stick with it.',
     'Os meus anos no mundo empresarial e a construção de várias empresas na área do imobiliário — essa parte do meu caminho não desapareceu. Para quem quer finalmente assumir esta parte da sua vida, tenho um formato próprio. Não vendo nada e não recomendo produtos. O que faço é garantir que percebes o que estás a fazer e que não desistes.'),
    ('Mehr zum Finanzcoaching', 'More on financial coaching', 'Mais sobre o coaching financeiro'),
    ('<b>Überblick schaffen</b> — Einnahmen, Ausgaben, Puffer. Ruhe statt Bauchgefühl.',
     '<b>Getting an overview</b> — income, spending, a cushion. Calm instead of guesswork.',
     '<b>Ganhar uma visão geral</b> — receitas, despesas, uma almofada. Calma em vez de intuição.'),
    ('<b>Erste Schritte</b> — sparen, anlegen, eine eigene Struktur aufbauen.',
     '<b>First steps</b> — saving, investing, building a structure of your own.',
     '<b>Primeiros passos</b> — poupar, investir, construir uma estrutura própria.'),
    ('<b>Weiterentwickeln</b> — bestehendes Vermögen ordnen und ausrichten.',
     '<b>Going further</b> — putting existing assets in order and giving them direction.',
     '<b>Ir mais longe</b> — pôr em ordem o património existente e dar-lhe direção.'),

    # --- Kontakt ----------------------------------------------------------
    ('Schreib mir, wenn du spürst, dass es Zeit ist.',
     'Write to me when you feel the time has come.',
     'Escreve-me quando sentires que chegou a altura.'),
    ('Ein erstes Gespräch verpflichtet zu nichts. Und wenn ich nicht die Richtige für dich bin, sage ich dir das offen — und nenne dir gern jemanden, der besser passt.',
     'A first conversation commits you to nothing. And if I’m not the right person for you, I’ll say so openly — and gladly point you to someone who fits better.',
     'Uma primeira conversa não te compromete a nada. E se eu não for a pessoa certa para ti, digo-to abertamente — e indico-te com todo o gosto alguém que sirva melhor.'),
    ('<span>Name</span>', '<span>Name</span>', '<span>Nome</span>'),
    ('<span>E-Mail</span>', '<span>Email</span>', '<span>E-mail</span>'),
    ('<span>Worum geht es?</span>', '<span>What’s it about?</span>', '<span>Do que se trata?</span>'),
    ('<span>Bitte frei lassen</span>', '<span>Please leave empty</span>', '<span>Deixar em branco</span>'),
    ('Ein paar Sätze reichen. Du musst nichts erklären, was du noch nicht erklären möchtest.',
     'A few sentences are enough. You don’t have to explain anything you don’t yet want to explain.',
     'Bastam algumas frases. Não tens de explicar nada que ainda não queiras explicar.'),
    ('Ich bin einverstanden, dass meine Angaben zur Bearbeitung meiner Anfrage gespeichert werden. Mehr dazu im',
     'I agree to my details being stored so that my enquiry can be dealt with. More on this in the',
     'Aceito que os meus dados sejam guardados para tratar o meu pedido. Mais sobre isto na'),
    ('>Datenschutz</a>', '>privacy notice</a>', '>política de privacidade</a>'),
    ('>Anfrage senden<', '>Send enquiry<', '>Enviar pedido<'),
    ('Lieber über WhatsApp', 'Message me on WhatsApp instead', 'Falar por WhatsApp'),
    ('Der Knopf öffnet dein E-Mail-Programm mit der fertigen Nachricht — abschicken musst du sie dort noch selbst.',
     'The button opens your email app with the message ready to go — you still send it from there yourself.',
     'O botão abre a tua aplicação de e-mail com a mensagem pronta — o envio fazes tu a partir daí.'),
    ("'Anfrage über die Website — '", "'Enquiry via the website — '", "'Pedido através do site — '"),
    ("'\\n\\n--\\nName: '", "'\\n\\n--\\nName: '", "'\\n\\n--\\nNome: '"),
    ("'\\nE-Mail: '", "'\\nEmail: '", "'\\nE-mail: '"),
    ('Dein E-Mail-Programm öffnet sich mit der fertigen Nachricht.',
     'Your email app is opening with the finished message.',
     'A tua aplicação de e-mail vai abrir com a mensagem pronta.'),

    # --- Fuß --------------------------------------------------------------
    ('Coaching ersetzt keine ärztliche Behandlung. Finanzcoaching ist keine Anlageberatung und keine Anlagevermittlung.',
     'Coaching is not a substitute for medical treatment. Financial coaching is neither investment advice nor investment brokerage.',
     'O coaching não substitui tratamento médico. O coaching financeiro não é consultoria nem intermediação de investimentos.'),

    # --- Bildbeschreibungen und Hinweise ----------------------------------
    ('title="Beispielpreis"', 'title="Example price"', 'title="Preço de exemplo"'),
    ('title="Platzhalter — echter Termin fehlt noch"',
     'title="Placeholder — the real date is still to come"',
     'title="Marcador — a data real ainda está por definir"'),
    ('alt="Andreia da Costa Jalali, Life und Business Coach in Düsseldorf"',
     'alt="Andreia da Costa Jalali, life and business coach in Düsseldorf"',
     'alt="Andreia da Costa Jalali, coach de vida e de negócios em Düsseldorf"'),
    ('alt="Andreia da Costa Jalali im Gespräch"',
     'alt="Andreia da Costa Jalali in conversation"',
     'alt="Andreia da Costa Jalali em conversa"'),
    ('alt="Workshop in kleiner Gruppe"',
     'alt="Workshop in a small group"',
     'alt="Workshop em pequeno grupo"'),
    ('title="CertyCoach zertifiziert"', 'title="Certified by CertyCoach"', 'title="Certificada pela CertyCoach"'),
    ('alt="CertyCoach zertifiziert"', 'alt="Certified by CertyCoach"', 'alt="Certificada pela CertyCoach"'),

    # --- Finanzcoaching-Seite ---------------------------------------------
    ('Geld ist kein<br><em>Charaktertest.</em>',
     'Money is not a<br><em>character test.</em>',
     'O dinheiro não é um<br><em>teste de carácter.</em>'),
    ('Es ist ein Handwerk. Und Handwerk darf man lernen — in jedem Alter, an jedem Punkt.',
     'It’s a craft. And a craft can be learned — at any age, from any starting point.',
     'É um ofício. E um ofício aprende-se — em qualquer idade, a partir de qualquer ponto.'),
    ('Warum ich das anbiete', 'Why I offer this', 'Porque faço isto'),
    ('Ich kenne beide Seiten von Geld.', 'I know both sides of money.', 'Conheço os dois lados do dinheiro.'),
    ('Vor meiner Arbeit als Coach habe ich Privatkunden bei einer großen Bank beraten. Ich habe gesehen, mit welchen Fragen Menschen dorthin kommen — und wie oft sie mit dem Gefühl wieder gehen, etwas nicht verstanden zu haben, das sie eigentlich hätten verstehen dürfen.',
     'Before my work as a coach I advised private clients at a large bank. I saw the questions people bring through the door — and how often they leave feeling they hadn’t understood something they had every right to understand.',
     'Antes do trabalho como coach, aconselhei clientes particulares num grande banco. Vi as perguntas com que as pessoas entram — e com que frequência saem a sentir que não perceberam algo que tinham todo o direito de perceber.'),
    ('Daneben baue ich seit über zehn Jahren mehrere Immobilienunternehmen mit auf. Ich weiß also nicht nur, wie man über Vermögen spricht, sondern wie es sich anfühlt, eines aufzubauen: die Zweifel am Anfang, die langen Strecken ohne sichtbaren Fortschritt, die Entscheidungen, die man trifft, bevor man sicher ist.',
     'Alongside that, I’ve spent more than ten years helping build several real-estate companies. So I know not only how to talk about wealth, but what it feels like to build it: the doubt at the start, the long stretches with nothing visible to show, the decisions you make before you’re sure.',
     'A par disso, há mais de dez anos que ajudo a construir várias empresas imobiliárias. Por isso sei não só falar sobre património, como sei o que é construí-lo: as dúvidas no início, os longos períodos sem nada de visível para mostrar, as decisões que se tomam antes de haver certezas.'),
    ('Was mich nicht loslässt, ist eine Beobachtung: Viele Menschen sind klug, arbeiten hart und verdienen gut — und wissen trotzdem nicht, wo ihr Geld eigentlich hingeht. Nicht aus Nachlässigkeit, sondern weil ihnen nie jemand gezeigt hat, dass sie sich das ansehen dürfen.',
     'One thing I keep coming back to: plenty of people are clever, work hard and earn well — and still don’t know where their money actually goes. Not out of carelessness, but because nobody ever showed them they were allowed to look.',
     'Há uma coisa a que volto sempre: há imensa gente inteligente, que trabalha muito e ganha bem — e mesmo assim não sabe para onde vai o seu dinheiro. Não por descuido, mas porque nunca ninguém lhe mostrou que podia olhar.'),
    ('Drei Stufen', 'Three levels', 'Três níveis'),
    ('Wir fangen da an, wo du stehst.', 'We start where you are.', 'Começamos onde tu estás.'),
    ('Es gibt keinen Mindeststand, ab dem man kommen darf. Manche starten mit einem Kontoauszug, den sie seit Monaten nicht angeschaut haben. Andere haben längst ein Portfolio und wollen es endlich verstehen statt nur besitzen.',
     'There’s no minimum balance you have to reach before you’re allowed to come. Some start with a bank statement they haven’t looked at for months. Others have had a portfolio for years and finally want to understand it rather than merely own it.',
     'Não é preciso um valor mínimo para poderes vir. Há quem comece com um extrato bancário que não abre há meses. Há quem tenha uma carteira há anos e queira finalmente percebê-la em vez de apenas a possuir.'),
    ('>Stufe 1<', '>Level 1<', '>Nível 1<'),
    ('>Stufe 2<', '>Level 2<', '>Nível 2<'),
    ('>Stufe 3<', '>Level 3<', '>Nível 3<'),
    ('<h3>Überblick schaffen</h3>', '<h3>Getting an overview</h3>', '<h3>Ganhar uma visão geral</h3>'),
    ('<h3>Erste Schritte</h3>', '<h3>First steps</h3>', '<h3>Primeiros passos</h3>'),
    ('<h3>Weiterentwickeln</h3>', '<h3>Going further</h3>', '<h3>Ir mais longe</h3>'),
    ('Für alle, bei denen Geld ein diffuses Unbehagen ist. Wir schauen gemeinsam hin: Was kommt rein, was geht raus, was bleibt. Wir bauen einen Puffer auf, der dir nachts Ruhe gibt, und räumen auf, was sich angesammelt hat. Am Ende kennst du deine Zahlen — und das allein verändert erstaunlich viel.',
     'For anyone who finds money a vague source of unease. We look at it together: what comes in, what goes out, what stays. We build a cushion that lets you sleep at night, and clear up what has piled up. At the end you know your numbers — and that alone changes a surprising amount.',
     'Para quem o dinheiro é um desconforto difuso. Olhamos para isso juntos: o que entra, o que sai, o que fica. Construímos uma almofada que te deixa dormir melhor e arrumamos o que se foi acumulando. No fim conheces os teus números — e só isso muda surpreendentemente muita coisa.'),
    ('Für alle, die anfangen wollen und nicht wissen, womit. Wir klären die Grundlagen: Wie funktioniert Sparen, das mehr ist als ein Konto? Was bedeuten Zins, Zeit und Risiko wirklich? Du baust eine Struktur auf, die zu deinem Leben passt — und lernst genug, um selbst zu entscheiden, statt jemandem glauben zu müssen.',
     'For anyone who wants to start and doesn’t know where. We go through the basics: how does saving work once it’s more than a bank account? What do interest, time and risk actually mean? You build a structure that fits your life — and learn enough to decide for yourself instead of having to take someone’s word for it.',
     'Para quem quer começar e não sabe por onde. Vemos as bases: como funciona poupar quando é mais do que uma conta? O que significam mesmo os juros, o tempo e o risco? Constróis uma estrutura que assenta na tua vida — e aprendes o suficiente para decidires por ti, em vez de teres de acreditar em alguém.'),
    ('Für alle, die schon etwas aufgebaut haben. Wir ordnen, was gewachsen ist, prüfen, ob es noch zu deinen Zielen passt, und schauen auf das große Bild: Ruhestand, Kinder, Selbstständigkeit, Immobilien. Nicht, um mehr zu haben — sondern um zu wissen, wofür.',
     'For anyone who has already built something. We put in order what has grown, check whether it still matches your goals, and look at the bigger picture: retirement, children, working for yourself, property. Not in order to have more — but to know what it’s for.',
     'Para quem já construiu alguma coisa. Pomos em ordem o que cresceu, vemos se ainda corresponde aos teus objetivos e olhamos para o quadro maior: reforma, filhos, trabalhar por conta própria, imobiliário. Não para ter mais — mas para saber para quê.'),
    ('>Wichtig<', '>Important<', '>Importante<'),
    ('Was ich ausdrücklich nicht mache.', 'What I explicitly don’t do.', 'O que não faço, para que fique claro.'),
    ('Ich bin keine Anlageberaterin und keine Vermittlerin. Ich empfehle dir keine Produkte, keine Fonds, keine Versicherungen und keine einzelnen Wertpapiere. Ich verkaufe nichts und bekomme von niemandem Provision — deshalb kann ich dir auch offen sagen, wenn etwas nicht zu dir passt.',
     'I’m not an investment adviser and not a broker. I recommend no products, no funds, no insurance and no individual securities. I sell nothing and take commission from no one — which is why I can tell you openly when something doesn’t suit you.',
     'Não sou consultora de investimentos nem intermediária. Não te recomendo produtos, fundos, seguros nem títulos. Não vendo nada e não recebo comissão de ninguém — por isso posso dizer-te abertamente quando alguma coisa não te serve.'),
    ('Ich mache auch keine Steuerberatung und keine Rechtsberatung. Wenn dein Anliegen dorthin gehört, sage ich dir das und nenne dir, wenn ich kann, jemanden.',
     'Nor do I give tax or legal advice. If that’s where your question belongs, I’ll say so and, where I can, point you to someone.',
     'Também não faço consultoria fiscal nem jurídica. Se a tua questão for por aí, digo-to e, se puder, indico-te alguém.'),
    ('<strong>Was ich mache:</strong>', '<strong>What I do:</strong>', '<strong>O que faço:</strong>'),
    ('Ich sorge dafür, dass du verstehst, was du tust. Dass du deine Zahlen kennst, deine Möglichkeiten einordnen kannst und dranbleibst, auch wenn es mühsam wird. Die Entscheidungen triffst du.',
     'I make sure you understand what you’re doing. That you know your numbers, can weigh up your options and stay with it, even when it gets tedious. The decisions are yours.',
     'Garanto que percebes o que estás a fazer. Que conheces os teus números, que sabes avaliar as tuas opções e que não desistes, mesmo quando custa. As decisões são tuas.'),
    # Achtung: ">Ablauf<" steht auch in der Navigation. Damit die Überschrift
    # auf der Finanzseite anders heißen kann, ist der Schlüssel hier länger.
    ('<p class="eyebrow">Ablauf</p>',
     '<p class="eyebrow">The process</p>',
     '<p class="eyebrow">O processo</p>'),
    ('So läuft es ab.', 'How it works.', 'Como funciona.'),
    ('>Schritt 1<', '>Step 1<', '>Passo 1<'),
    ('>Schritt 2<', '>Step 2<', '>Passo 2<'),
    ('>Schritt 3<', '>Step 3<', '>Passo 3<'),
    ('<h3>Erstgespräch</h3>', '<h3>First conversation</h3>', '<h3>Primeira conversa</h3>'),
    ('<h3>Bestandsaufnahme</h3>', '<h3>Taking stock</h3>', '<h3>Ponto de situação</h3>'),
    ('<h3>Umsetzung</h3>', '<h3>Putting it into practice</h3>', '<h3>Pôr em prática</h3>'),
    ('Dreißig Minuten, kostenlos. Du erzählst, wo du stehst. Ich sage dir, welche Stufe zu dir passt — und ob ich die Richtige für dich bin.',
     'Thirty minutes, free of charge. You tell me where you stand. I tell you which level suits you — and whether I’m the right person for you.',
     'Trinta minutos, gratuitos. Contas-me onde estás. Digo-te que nível te serve — e se sou a pessoa certa para ti.'),
    ('Eine ausführliche Sitzung, in der wir alles auf den Tisch legen. Danach weißt du, wo du stehst — oft zum ersten Mal seit Langem.',
     'A thorough session in which we put everything on the table. Afterwards you know where you stand — often for the first time in a long while.',
     'Uma sessão aprofundada em que pomos tudo em cima da mesa. Depois sabes onde estás — muitas vezes pela primeira vez em muito tempo.'),
    ('Wir arbeiten in Etappen, mit konkreten Schritten zwischen den Terminen. Wie viele es werden, hängt davon ab, was du vorhast.',
     'We work in stages, with concrete steps between appointments. How many there’ll be depends on what you have in mind.',
     'Trabalhamos por etapas, com passos concretos entre as sessões. Quantas serão depende do que tens em mente.'),
    ('>Einzelsitzung · {{preise.finanzcoaching_dauer}} · vor Ort in Düsseldorf oder online · {{preise.finanzcoaching}}<',
     '>Single session · {{preise.finanzcoaching_dauer}} · in person in Düsseldorf or online · {{preise.finanzcoaching}}<',
     '>Sessão individual · {{preise.finanzcoaching_dauer}} · presencial em Düsseldorf ou online · {{preise.finanzcoaching}}<'),
    ('Der erste Schritt ist ein Gespräch, kein Kontoauszug.',
     'The first step is a conversation, not a bank statement.',
     'O primeiro passo é uma conversa, não um extrato bancário.'),
    ('Du musst nichts vorbereiten und nichts offenlegen, bevor du weißt, ob es passt.',
     'You don’t have to prepare anything or disclose anything before you know whether it’s a fit.',
     'Não tens de preparar nada nem de mostrar nada antes de saberes se serve.'),
    ('Zurück zur Startseite', 'Back to the home page', 'Voltar à página inicial'),
    ('title="Beispielwert — wird gemeinsam festgelegt"',
     'title="Example figure — agreed together"',
     'title="Valor de exemplo — definido em conjunto"'),

    # --- hnc: Abschnitt auf der Startseite ---------------------------------
    ('Zu mir kommt man auf zwei Wegen. Die meisten über das Gespräch. Und manche über den Körper, weil nicht jeder Mensch über Worte erreichbar ist und sich manches leichter löst, wenn man es nicht erklären muss. Beides gehört bei mir zusammen; was zu dir passt, finden wir gemeinsam heraus.',
     'People come to me by two routes. Most through conversation. And some through the body, because not everyone can be reached through words and some things come loose more easily when you don’t have to explain them. With me the two belong together; which one suits you, we work out between us.',
     'Chega-se a mim por dois caminhos. A maioria pela conversa. E alguns pelo corpo, porque nem toda a gente se deixa alcançar pelas palavras e há coisas que se soltam mais facilmente quando não é preciso explicá-las. Comigo os dois andam juntos; qual deles te serve, descobrimos em conjunto.'),
    ('>Der zweite Weg<', '>The second route<', '>O segundo caminho<'),
    ('<h2>Wenn Worte nicht reichen.</h2>',
     '<h2>When words aren’t enough.</h2>',
     '<h2>Quando as palavras não chegam.</h2>'),
    ('Manches lässt sich nicht bereden. Nicht, weil man nicht wollte, sondern weil es keine Worte dafür gibt — oder weil sie an der Sache vorbeigehen.',
     'Some things can’t be talked through. Not because you wouldn’t want to, but because there are no words for them — or because the words miss the point.',
     'Há coisas que não se resolvem a falar. Não por falta de vontade, mas porque não há palavras para elas — ou porque as palavras passam ao lado.'),
    ('Dann arbeite ich mit den Händen. <em>hnc</em> ist eine ruhige, manuelle Arbeit am Nervensystem, in der Arbeitsweise vergleichbar mit Physiotherapie oder Osteopathie. Du liegst, du bleibst angezogen, du musst nichts erklären.',
     'Then I work with my hands. <em>hnc</em> is quiet, hands-on work with the nervous system, close in approach to physiotherapy or osteopathy. You lie down, you stay dressed, you don’t have to explain anything.',
     'Então trabalho com as mãos. O <em>hnc</em> é um trabalho manual e calmo com o sistema nervoso, com uma abordagem próxima da fisioterapia ou da osteopatia. Ficas deitado, vestido, e não tens de explicar nada.'),
    ('Eine Stunde, vor Ort in Düsseldorf. Eine Grundbehandlung sind meist zwei Sitzungen.',
     'One hour, in person in Düsseldorf. A basic course is usually two sessions.',
     'Uma hora, presencial em Düsseldorf. O trabalho de base são normalmente duas sessões.'),
    ('>Mehr zu hnc</a>', '>More on hnc</a>', '>Mais sobre o hnc</a>'),
    ('alt="hnc — ruhige Arbeit am Nervensystem"',
     'alt="hnc — quiet work with the nervous system"',
     'alt="hnc — trabalho calmo com o sistema nervoso"'),

    # --- hnc: eigene Seite -------------------------------------------------
    ('>Körperarbeit<', '>Bodywork<', '>Trabalho corporal<'),
    ('Wenn Worte<br><em>nicht reichen.</em>',
     'When words<br><em>aren’t enough.</em>',
     'Quando as palavras<br><em>não chegam.</em>'),
    ('Manche Menschen erreicht man über das Gespräch. Andere über den Körper. Für den zweiten Weg arbeite ich mit hnc.',
     'Some people are reached through conversation. Others through the body. For the second route I work with hnc.',
     'Há pessoas que se alcançam pela conversa. Outras pelo corpo. Para o segundo caminho trabalho com hnc.'),
    ('Was hnc ist', 'What hnc is', 'O que é o hnc'),
    ('Eine ruhige, manuelle Arbeit am Nervensystem.',
     'Quiet, hands-on work with the nervous system.',
     'Um trabalho manual e calmo com o sistema nervoso.'),
    ('hnc steht für human neuro cybrainetics. Ich arbeite mit den Händen, sehr ruhig, an Punkten, über die das Nervensystem erreichbar ist. In der Arbeitsweise ist das vergleichbar mit Physiotherapie oder Osteopathie — nur dass es nicht um einen bestimmten Muskel oder ein bestimmtes Gelenk geht, sondern um die Spannung dahinter.',
     'hnc stands for human neuro cybrainetics. I work with my hands, very quietly, at points through which the nervous system can be reached. In approach it is close to physiotherapy or osteopathy — except that it isn’t about a particular muscle or a particular joint, but about the tension behind it.',
     'hnc significa human neuro cybrainetics. Trabalho com as mãos, muito devagar, em pontos por onde o sistema nervoso é alcançável. Na abordagem é próximo da fisioterapia ou da osteopatia — só que não se trata de um músculo ou de uma articulação em concreto, mas da tensão que está por trás.'),
    ('Menschen nehmen unterschiedlich auf: die einen über das Hören, die anderen über das Sehen, wieder andere über das Spüren. Wer im Gespräch nicht weiterkommt, kommt manchmal über den Körper an einen Punkt, den Worte nicht erreichen — weil sich dabei nichts erklären lässt und auch nichts erklärt werden muss.',
     'People take things in differently: some through hearing, some through seeing, others through feeling. When talking gets you nowhere, the body sometimes reaches a place that words don’t — because nothing there can be explained, and nothing has to be.',
     'As pessoas recebem de maneiras diferentes: umas pela audição, outras pela visão, outras pelo tato. Quem não avança na conversa chega por vezes, através do corpo, a um ponto onde as palavras não chegam — porque ali não há nada a explicar, nem é preciso.'),
    ('Du bleibst dabei angezogen und ansprechbar. Es wird nichts eingerenkt, nichts gedehnt, nichts geknetet.',
     'You stay dressed and awake throughout. Nothing is clicked into place, nothing is stretched, nothing is kneaded.',
     'Ficas vestido e desperto durante todo o tempo. Nada é destorcido, nada é esticado, nada é amassado.'),
    ('Eine Stunde, im Liegen.', 'One hour, lying down.', 'Uma hora, deitado.'),
    ('>Zu Beginn<', '>At the start<', '>No início<'),
    ('>Danach<', '>Afterwards<', '>No fim<'),
    ('<h3>Kurzes Gespräch</h3>', '<h3>A short conversation</h3>', '<h3>Uma conversa curta</h3>'),
    ('<h3>Die Arbeit selbst</h3>', '<h3>The work itself</h3>', '<h3>O trabalho em si</h3>'),
    ('<h3>Zeit zum Ankommen</h3>', '<h3>Time to land</h3>', '<h3>Tempo para aterrar</h3>'),
    ('Du erzählst mir, was dich herführt und was körperlich gerade da ist. Das dauert ein paar Minuten, keine Anamnese, kein Fragebogen.',
     'You tell me what brings you here and what is going on in your body. That takes a few minutes — no case history, no questionnaire.',
     'Contas-me o que te traz aqui e o que se passa no teu corpo. São uns minutos — sem histórico clínico, sem questionário.'),
    ('Du liegst, ich arbeite mit den Händen. Die meisten werden dabei sehr ruhig. Manche schlafen ein. Reden musst du nicht.',
     'You lie down, I work with my hands. Most people go very quiet. Some fall asleep. You don’t have to talk.',
     'Ficas deitado, eu trabalho com as mãos. A maioria fica muito calma. Há quem adormeça. Não tens de falar.'),
    ('Am Ende braucht es meist einen Moment. Ich sage dir, was mir aufgefallen ist, und wir schauen, ob eine zweite Sitzung sinnvoll ist.',
     'At the end most people need a moment. I tell you what I noticed, and we look at whether a second session makes sense.',
     'No fim, a maioria precisa de um momento. Digo-te o que me chamou a atenção e vemos se faz sentido uma segunda sessão.'),
    ('Eine Grundbehandlung besteht in der Regel aus zwei Sitzungen — die zweite baut auf der ersten auf. Ob es danach weitergeht, entscheidest du.',
     'A basic course is usually two sessions — the second builds on the first. Whether it goes on after that is your decision.',
     'O trabalho de base são normalmente duas sessões — a segunda assenta na primeira. Se continua depois disso, decides tu.'),
    ('>Einzelsitzung · {{preise.hnc_dauer}} · vor Ort in Düsseldorf · {{preise.hnc}}<',
     '>Single session · {{preise.hnc_dauer}} · in person in Düsseldorf · {{preise.hnc}}<',
     '>Sessão individual · {{preise.hnc_dauer}} · presencial em Düsseldorf · {{preise.hnc}}<'),
    ('Was hnc nicht ist.', 'What hnc is not.', 'O que o hnc não é.'),
    ('hnc ist keine Heilbehandlung. Ich stelle keine Diagnosen, behandle keine Krankheiten und ersetze weder Ärztin noch Therapeut. Wenn etwas in ärztliche Hände gehört, sage ich dir das.',
     'hnc is not medical treatment. I make no diagnoses, I treat no illnesses, and I am no substitute for a doctor or a therapist. If something belongs in medical hands, I’ll tell you so.',
     'O hnc não é tratamento médico. Não faço diagnósticos, não trato doenças e não substituo médico nem terapeuta. Se algo pertence a mãos médicas, digo-to.'),
    ('Ich verspreche auch keine Ergebnisse. Was ich anbiete, ist eine Stunde ruhige Arbeit und meine Aufmerksamkeit — was daraus entsteht, ist bei jedem anders.',
     'Nor do I promise results. What I offer is an hour of quiet work and my full attention — what comes of it is different for everyone.',
     'Também não prometo resultados. O que ofereço é uma hora de trabalho calmo e a minha atenção — o que daí resulta é diferente para cada pessoa.'),
    ('Es gibt keine Wunderheilung, aber wer ein paar Themen in seinem „Rucksack des Lebens" mit sich herum schleppt, die kein traditioneller Doktor mit Skalpell und Tabletten lösen kann, ist hier an der richtigen Adresse!',
     'There is no miracle cure, but anyone carrying a few things around in their “rucksack of life” that no traditional doctor can fix with a scalpel and pills has come to the right place!',
     'Não há curas milagrosas, mas quem carrega umas quantas coisas na sua «mochila da vida» que nenhum médico tradicional resolve com bisturi e comprimidos está no sítio certo!'),
    ('Malte W. · Google-Rezension', 'Malte W. · Google review', 'Malte W. · avaliação no Google'),
    ('Am einfachsten probierst du es aus.', 'The simplest thing is to try it.', 'O mais simples é experimentares.'),
    ('Wenn du nicht weißt, ob das etwas für dich ist: schreib mir, dann klären wir das in fünf Minuten.',
     'If you don’t know whether this is for you: write to me and we’ll settle it in five minutes.',
     'Se não sabes se isto é para ti: escreve-me e resolvemos isso em cinco minutos.'),
]

# ---------------------------------------------------------------------------
# Werte aus inhalte.json: (deutsch, englisch, portugiesisch)
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# Fragen und Antworten (eigene Seite)
# ---------------------------------------------------------------------------
TEXTE += [
    ('Fragen und Antworten', 'Questions and answers', 'Perguntas frequentes'),
    ('Was Menschen<br><em>vorher wissen wollen.</em>',
     'What people<br><em>want to know first.</em>',
     'O que as pessoas<br><em>querem saber antes.</em>'),
    ('Die Fragen, die mir am häufigsten gestellt werden — offen beantwortet, damit du nicht erst anrufen musst, um sie zu klären.',
     'The questions I’m asked most often, answered openly — so you don’t have to call just to find out.',
     'As perguntas que mais me fazem, respondidas às claras — para não teres de telefonar só para saber.'),

    ('Was kostet ein Coaching bei dir?', 'What does coaching with you cost?',
     'Quanto custa um coaching contigo?'),
    ('Das Erstgespräch ist kostenlos und dauert 30 Minuten. Eine einzelne Sitzung kostet {{preise.coaching}} für {{preise.coaching_dauer}}. Wer länger mit mir arbeiten möchte, nimmt ein Paket mit vier, acht oder sechzehn Sitzungen — alle Preise stehen offen auf der <a href="index.html#pakete">Startseite</a>. Pakete sind ab dem Kauf zwölf Monate lang einlösbar.',
     'The first conversation is free and lasts 30 minutes. A single session costs {{preise.coaching}} for {{preise.coaching_dauer}}. If you want to work with me for longer, you take a package of four, eight or sixteen sessions — all prices are set out openly on the <a href="index.html#pakete">home page</a>. Packages can be used up over twelve months from the date of purchase.',
     'A primeira conversa é gratuita e dura 30 minutos. Uma sessão individual custa {{preise.coaching}} por {{preise.coaching_dauer}}. Quem quiser um acompanhamento mais longo escolhe um pacote de quatro, oito ou dezasseis sessões — os preços estão todos à vista na <a href="index.html#pakete">página inicial</a>. Os pacotes podem ser usados ao longo de doze meses a contar da compra.'),

    ('Wie läuft das erste Gespräch ab?', 'What happens in the first conversation?',
     'Como é a primeira conversa?'),
    ('Telefonisch oder online, 30 Minuten, kostenlos und unverbindlich. Du erzählst mir, worum es geht, und wir schauen gemeinsam, was du brauchst. Danach entscheidest du in Ruhe, ob und wie es weitergeht.',
     'By phone or online, 30 minutes, free and without obligation. You tell me what it’s about and we look together at what you need. Afterwards you decide in your own time whether and how to go on.',
     'Por telefone ou online, 30 minutos, gratuita e sem compromisso. Contas-me do que se trata e vemos juntos do que precisas. Depois decides com calma se queres continuar e como.'),

    ('Muss ich mich vorbereiten?', 'Do I need to prepare anything?',
     'Preciso de preparar alguma coisa?'),
    ('Nein. Du brauchst keine Unterlagen, keine Vorgeschichte und keine fertige Frage. Die meisten wissen vor dem ersten Termin gar nicht genau, was sie erwartet — das ist völlig in Ordnung.',
     'No. You need no documents, no backstory and no finished question. Most people have no clear idea what to expect before the first session — that’s perfectly fine.',
     'Não. Não precisas de documentos, de uma história pronta nem de uma pergunta bem formulada. A maioria não sabe ao certo o que a espera na primeira sessão — e isso não é problema nenhum.'),

    ('Wie viele Sitzungen brauche ich?', 'How many sessions will I need?',
     'De quantas sessões vou precisar?'),
    ('Das entscheiden wir nach dem Erstgespräch gemeinsam. In einem einzelnen Termin verändert sich selten wirklich etwas, deshalb arbeite ich meistens über einen Zeitraum. Wie lang dieser Zeitraum ist, bestimmst du mit.',
     'We decide that together after the first conversation. A single session rarely changes much, so I usually work over a stretch of time. How long that stretch is, you help decide.',
     'Decidimos isso juntos depois da primeira conversa. Numa sessão isolada raramente muda alguma coisa a sério, por isso costumo trabalhar ao longo de algum tempo. Quanto tempo, decides tu também.'),

    ('Ist Coaching dasselbe wie Therapie?', 'Is coaching the same as therapy?',
     'Coaching é o mesmo que terapia?'),
    ('Nein. Coaching ersetzt keine ärztliche oder psychotherapeutische Behandlung, und ich stelle keine Diagnosen. In der Therapie geht es oft um die Aufarbeitung von etwas Vergangenem; bei mir geht es um Klarheit über das, was jetzt ist, und über deine nächsten Schritte. Wenn ich merke, dass etwas in ärztliche oder therapeutische Hände gehört, sage ich dir das offen.',
     'No. Coaching is not a substitute for medical or psychotherapeutic treatment, and I don’t diagnose. Therapy often works through something from the past; with me it’s about clarity on what is happening now and on your next steps. If I see that something belongs in medical or therapeutic hands, I’ll tell you so plainly.',
     'Não. O coaching não substitui tratamento médico ou psicoterapêutico e eu não faço diagnósticos. A terapia trabalha muitas vezes o que ficou do passado; comigo trata-se de ganhar clareza sobre o que se passa agora e sobre os próximos passos. Se vir que algo pertence a mãos médicas ou terapêuticas, digo-te com toda a franqueza.'),

    ('Findet das in Düsseldorf statt oder online?', 'Does this happen in Düsseldorf or online?',
     'Isto é em Düsseldorf ou online?'),
    ('Beides. Wir sehen uns in meinen Räumen in Düsseldorf, oder wir machen es online, wenn dir das lieber ist oder der Weg zu weit wäre.',
     'Both. We meet in my rooms in Düsseldorf, or we do it online if you prefer that or the journey would be too far.',
     'As duas coisas. Encontramo-nos no meu espaço em Düsseldorf, ou fazemos online se preferires ou se a viagem for longa de mais.'),

    ('In welchen Sprachen arbeitest du?', 'Which languages do you work in?',
     'Em que línguas trabalhas?'),
    ('Auf Deutsch, Englisch und Portugiesisch. Über Gefühle spricht man am ehrlichsten in der Sprache, in der man denkt — du musst dich bei mir nicht erst übersetzen.',
     'German, English and Portuguese. People speak most honestly about feelings in the language they think in — with me you don’t have to translate yourself first.',
     'Alemão, inglês e português. Fala-se dos sentimentos com mais verdade na língua em que se pensa — comigo não tens de te traduzir primeiro.'),

    ('Was ist hnc?', 'What is hnc?', 'O que é o hnc?'),
    ('hnc steht für human neuro cybrainetics: eine ruhige, manuelle Arbeit am Nervensystem, in der Arbeitsweise vergleichbar mit Physiotherapie oder Osteopathie. Du liegst, bleibst angezogen und musst nichts erklären. Eine Sitzung dauert {{preise.hnc_dauer}} und kostet {{preise.hnc}}; eine Grundbehandlung sind meist zwei Sitzungen. hnc ist keine Heilbehandlung — ich behandle keine Krankheiten und verspreche keine Ergebnisse. <a href="hnc.html">Mehr dazu hier.</a>',
     'hnc stands for human neuro cybrainetics: quiet, hands-on work with the nervous system, close in approach to physiotherapy or osteopathy. You lie down, stay dressed and don’t have to explain anything. A session lasts {{preise.hnc_dauer}} and costs {{preise.hnc}}; a basic course is usually two sessions. hnc is not a medical treatment — I don’t treat illnesses and I promise no results. <a href="hnc.html">More about it here.</a>',
     'hnc significa human neuro cybrainetics: um trabalho manual e calmo com o sistema nervoso, com uma abordagem próxima da fisioterapia ou da osteopatia. Ficas deitado, vestido, e não tens de explicar nada. Uma sessão dura {{preise.hnc_dauer}} e custa {{preise.hnc}}; um tratamento de base são normalmente duas sessões. O hnc não é um tratamento médico — não trato doenças e não prometo resultados. <a href="hnc.html">Sabe mais aqui.</a>'),

    ('Ist Finanzcoaching eine Anlageberatung?', 'Is financial coaching investment advice?',
     'O coaching financeiro é consultoria de investimentos?'),
    ('Nein. Ich verkaufe keine Produkte, empfehle keine Papiere und vermittle nichts. Es geht darum, dass du deine eigenen Zahlen verstehst und selbst entscheiden kannst. Eine Sitzung dauert {{preise.finanzcoaching_dauer}} und kostet {{preise.finanzcoaching}}. <a href="finanzcoaching.html">Mehr dazu hier.</a>',
     'No. I sell no products, recommend no securities and broker nothing. The point is that you understand your own numbers and can decide for yourself. A session lasts {{preise.finanzcoaching_dauer}} and costs {{preise.finanzcoaching}}. <a href="finanzcoaching.html">More about it here.</a>',
     'Não. Não vendo produtos, não recomendo títulos e não faço intermediação. A ideia é que percebas as tuas próprias contas e possas decidir por ti. Uma sessão dura {{preise.finanzcoaching_dauer}} e custa {{preise.finanzcoaching}}. <a href="finanzcoaching.html">Sabe mais aqui.</a>'),

    ('Was sind die Retreats?', 'What are the retreats?', 'O que são os retiros?'),
    ('Ein Wochenende heraus aus dem Alltag, in kleiner Gruppe, {{preise.retreat_ab}}. Kein Programm, das abgearbeitet wird, sondern Zeit, Stille und ein Rahmen, in dem sich etwas lösen darf. Die nächsten Termine stehen noch nicht fest — wer auf der Liste steht, erfährt es als Erstes.',
     'A weekend away from everyday life, in a small group, {{preise.retreat_ab}}. Not a programme to work through, but time, quiet and room for something to loosen. The next dates aren’t fixed yet — whoever is on the list hears first.',
     'Um fim de semana longe do quotidiano, em pequeno grupo, {{preise.retreat_ab}}. Não um programa a cumprir, mas tempo, silêncio e espaço para algo se soltar. As próximas datas ainda não estão marcadas — quem estiver na lista é o primeiro a saber.'),

    ('Bleibt das, was ich erzähle, unter uns?', 'Does what I say stay between us?',
     'O que eu contar fica entre nós?'),
    ('Ja. Alles, was in einem Coaching besprochen wird, bleibt zwischen uns. Ich gebe keine Inhalte an Dritte weiter.',
     'Yes. Everything discussed in a coaching session stays between us. I pass nothing on to anyone else.',
     'Sim. Tudo o que é falado numa sessão de coaching fica entre nós. Não passo nada a terceiros.'),

    ('Deine Frage steht nicht dabei?', 'Your question isn’t here?',
     'A tua pergunta não está aqui?'),
    ('Dann schreib sie mir einfach. Ich antworte selbst, und es kostet dich nichts.',
     'Then just write it to me. I answer myself, and it costs you nothing.',
     'Então escreve-a. Respondo eu própria, e não te custa nada.'),
]


# ---------------------------------------------------------------------------
# Hypnose (eigene Seite, Karte auf der Startseite, Frage auf der Fragenseite)
# ---------------------------------------------------------------------------
TEXTE += [
    ('>Hypnose<', '>Hypnosis<', '>Hipnose<'),
    ('Der Weg<br><em>nach innen.</em>',
     'The way<br><em>inward.</em>',
     'O caminho<br><em>para dentro.</em>'),
    ('Hypnose ist ein natürlicher Zustand tiefer Entspannung, in dem die Aufmerksamkeit nach innen gerichtet ist.',
     'Hypnosis is a natural state of deep relaxation in which your attention is turned inward.',
     'A hipnose é um estado natural de relaxamento profundo em que a atenção está voltada para dentro.'),

    ('Was Hypnose ist', 'What hypnosis is', 'O que é a hipnose'),
    ('Ein Zustand, den du kennst.', 'A state you already know.', 'Um estado que já conheces.'),
    ('Diesen Zustand kennst du aus dem Alltag, zum Beispiel, wenn du beim Tagträumen oder in ein Buch vertieft die Zeit vergisst.',
     'You know this state from everyday life — when you daydream, for instance, or lose track of time absorbed in a book.',
     'Conheces este estado do dia a dia — quando devaneias, por exemplo, ou te perdes num livro e já não dás pelo tempo a passar.'),
    ('Im Coaching nutze ich diesen Zustand, um dir einen leichteren Zugang zu inneren Bildern, Gefühlen und Erinnerungen zu ermöglichen. Viele Muster und Überzeugungen laufen automatisch ab und sind uns im Alltag nicht bewusst. In der Hypnose kannst du sie in einem geschützten Rahmen wahrnehmen und neue Perspektiven entwickeln.',
     'In coaching I use this state to give you easier access to inner images, feelings and memories. Many patterns and beliefs run automatically and stay out of sight in everyday life. In hypnosis you can notice them within a sheltered setting and develop new perspectives.',
     'No coaching uso este estado para te dar um acesso mais fácil a imagens interiores, emoções e memórias. Muitos padrões e crenças funcionam automaticamente e passam-nos ao lado no dia a dia. Em hipnose podes percebê-los num enquadramento protegido e desenvolver novas perspetivas.'),
    ('Eine besondere Form ist die Regressionshypnose. Dabei schauen wir behutsam auf Erfahrungen aus der Vergangenheit, die mit deinem aktuellen Anliegen in Verbindung stehen, und entwickeln einen neuen, entlastenden Umgang damit.',
     'One particular form is regression hypnosis. In it we look gently at experiences from the past that are connected with what brings you here now, and develop a new, lighter way of dealing with them.',
     'Uma forma particular é a hipnose de regressão. Nela olhamos com cuidado para experiências do passado ligadas ao que te traz aqui agora e desenvolvemos uma forma nova e mais leve de lidar com elas.'),

    ('Was in der Trance geschieht', 'What happens in trance', 'O que acontece em transe'),
    ('Der innere Kritiker tritt zurück.',
     'The inner critic steps back.',
     'O crítico interior dá um passo atrás.'),
    ('In der Trance treten der analysierende Verstand und der innere Kritiker etwas in den Hintergrund. Dadurch fällt es vielen Menschen leichter, sich auf neue Gedanken, Bilder und Möglichkeiten einzulassen. Alte Muster und innere Konflikte lassen sich in diesem Zustand ruhig betrachten und verändern.',
     'In trance the analysing mind and the inner critic move somewhat into the background. That makes it easier for many people to open up to new thoughts, images and possibilities. In this state old patterns and inner conflicts can be looked at calmly, and changed.',
     'Em transe, a mente analítica e o crítico interior passam um pouco para segundo plano. Por isso é mais fácil, para muita gente, abrir-se a novos pensamentos, imagens e possibilidades. Neste estado, padrões antigos e conflitos interiores podem ser olhados com calma e transformados.'),
    ('Viele Menschen erleben Hypnose als tief entspannend. Sie kann dich dabei unterstützen, zur Ruhe zu kommen, dich selbst besser zu spüren und dein Wohlbefinden zu stärken.',
     'Many people experience hypnosis as deeply relaxing. It can help you settle, feel yourself more clearly and strengthen your sense of wellbeing.',
     'Muitas pessoas vivem a hipnose como profundamente relaxante. Pode ajudar-te a acalmar, a sentires-te melhor a ti e a reforçar o teu bem-estar.'),

    ('So läuft eine Sitzung ab', 'How a session goes', 'Como decorre uma sessão'),
    ('Hypnose ist Teamarbeit.', 'Hypnosis is teamwork.', 'A hipnose é trabalho de equipa.'),
    ('<h3>Anliegen und Ziel</h3>', '<h3>What you bring</h3>', '<h3>O que te traz aqui</h3>'),
    ('<h3>In die Trance</h3>', '<h3>Into trance</h3>', '<h3>Entrar em transe</h3>'),
    ('<h3>Zurück in den Alltag</h3>', '<h3>Back to everyday life</h3>', '<h3>Regresso ao dia a dia</h3>'),
    ('Zu Beginn sprechen wir über dein Anliegen und dein Ziel.',
     'At the start we talk about what brings you and what you want to reach.',
     'No início falamos sobre o que te traz aqui e sobre o teu objetivo.'),
    ('Danach führe ich dich achtsam und in deinem Tempo in einen entspannten Zustand. Ich begleite dich mit Worten, Bildern oder gezielten Fragen. Du bleibst dabei jederzeit bei vollem Bewusstsein, kannst antworten und den Prozess aktiv mitgestalten.',
     'Then I guide you mindfully, at your own pace, into a relaxed state. I accompany you with words, images or specific questions. Throughout you stay fully conscious, you can answer, and you actively shape the process.',
     'Depois conduzo-te com atenção, ao teu ritmo, a um estado relaxado. Acompanho-te com palavras, imagens ou perguntas dirigidas. Mantens-te sempre em plena consciência, podes responder e moldar ativamente o processo.'),
    ('Zum Abschluss verankern wir die neuen Erkenntnisse und Bilder, und du kommst gestärkt und erfrischt zurück in den Alltag.',
     'At the end we anchor the new insights and images, and you return to everyday life stronger and refreshed.',
     'No fim, ancoramos as novas perceções e imagens e regressas ao dia a dia com mais força e energia renovada.'),
    ('Es zeigt sich nur das, was du bereit bist anzuschauen, und du entscheidest selbst, welche Schritte du gehst. Der Schlüssel zur Veränderung liegt in dir. Trance ist ein vertrauter Zustand, der sich sicher und angenehm anfühlt.',
     'Only what you’re ready to look at shows itself, and you decide for yourself which steps to take. The key to change lies in you. Trance is a familiar state, and it feels safe and pleasant.',
     'Só surge aquilo que quiseres olhar, e és tu que decides que passos dás. A chave da mudança está em ti. O transe é um estado familiar, que se sente seguro e agradável.'),
    ('>Einzelsitzung · {{preise.hypnose_dauer}} · {{preise.hypnose}}<',
     '>Single session · {{preise.hypnose_dauer}} · {{preise.hypnose}}<',
     '>Sessão individual · {{preise.hypnose_dauer}} · {{preise.hypnose}}<'),

    ('<p class="eyebrow">Themen</p>',
     '<p class="eyebrow">Topics</p>',
     '<p class="eyebrow">Temas</p>'),
    ('Wobei ich dich im Coaching begleite.',
     'Where I accompany you in coaching.',
     'Em que te acompanho no coaching.'),
    ('<li>Innere Blockaden und limitierende Glaubenssätze erkennen</li>',
     '<li>Recognising inner blocks and limiting beliefs</li>',
     '<li>Reconhecer bloqueios interiores e crenças limitadoras</li>'),
    ('<li>Stress, Anspannung und Sorgen im Alltag</li>',
     '<li>Stress, tension and everyday worries</li>',
     '<li>Stress, tensão e preocupações do dia a dia</li>'),
    ('<li>Selbstwert und Selbstvertrauen stärken</li>',
     '<li>Strengthening self-worth and self-confidence</li>',
     '<li>Reforçar a autoestima e a autoconfiança</li>'),
    ('<li>Mehr Gelassenheit und innere Ruhe</li>',
     '<li>More composure and inner calm</li>',
     '<li>Mais serenidade e calma interior</li>'),
    ('<li>Emotionale Balance und ein achtsamer Umgang mit Gefühlen</li>',
     '<li>Emotional balance and a mindful way with feelings</li>',
     '<li>Equilíbrio emocional e uma relação atenta com as emoções</li>'),
    ('<li>Alte Muster und Verhaltensweisen verändern</li>',
     '<li>Changing old patterns and behaviours</li>',
     '<li>Mudar padrões e comportamentos antigos</li>'),
    ('<li>Gewohnheiten, die dir nicht mehr dienen, loslassen</li>',
     '<li>Letting go of habits that no longer serve you</li>',
     '<li>Largar hábitos que já não te servem</li>'),
    ('<li>Persönliche Entwicklung und mehr Klarheit über deine Ziele</li>',
     '<li>Personal development and more clarity about your goals</li>',
     '<li>Desenvolvimento pessoal e mais clareza sobre os teus objetivos</li>'),
    ('<li>Verbindung zu dir selbst und deinen Bedürfnissen</li>',
     '<li>Connection with yourself and your own needs</li>',
     '<li>Ligação contigo e com aquilo de que precisas</li>'),
    ('<li>Innere Ressourcen und Kraftquellen entdecken</li>',
     '<li>Discovering inner resources and sources of strength</li>',
     '<li>Descobrir recursos interiores e fontes de força</li>'),
    ('<li>Entspannung und Erholung im Alltag</li>',
     '<li>Relaxation and recovery in everyday life</li>',
     '<li>Relaxamento e descanso no dia a dia</li>'),
    ('<li>Neue Perspektiven bei Veränderungen und Übergängen im Leben</li>',
     '<li>New perspectives in times of change and transition</li>',
     '<li>Novas perspetivas em fases de mudança e transição</li>'),

    ('Hypnose ist eine Einladung.', 'Hypnosis is an invitation.', 'A hipnose é um convite.'),
    ('Dich selbst tiefer zu entdecken und sanft an deinen Anliegen zu arbeiten. Ich freue mich, dich auf deinem Weg ein Stück zu begleiten.',
     'To discover yourself more deeply and to work gently on what matters to you. I’d be glad to walk part of the way with you.',
     'A descobrires-te mais a fundo e a trabalhares com suavidade naquilo que te importa. Terei muito gosto em acompanhar-te um pedaço do caminho.'),

    # --- Karte auf der Startseite und Zeile im Lebenslauf ------------------
    ('Ein natürlicher Zustand tiefer Entspannung, in dem die Aufmerksamkeit nach innen geht. Dort werden Muster und Überzeugungen sichtbar, die sonst automatisch ablaufen — und du kannst neue Perspektiven entwickeln.',
     'A natural state of deep relaxation in which attention turns inward. There, patterns and beliefs that otherwise run automatically become visible — and you can develop new perspectives.',
     'Um estado natural de relaxamento profundo em que a atenção se volta para dentro. Aí tornam-se visíveis padrões e crenças que de outro modo funcionam em automático — e podes desenvolver novas perspetivas.'),
    ('>Einzelsitzung · {{preise.hypnose_dauer}} · {{preise.hypnose}} · <',
     '>Single session · {{preise.hypnose_dauer}} · {{preise.hypnose}} · <',
     '>Sessão individual · {{preise.hypnose_dauer}} · {{preise.hypnose}} · <'),
    ('>Mehr zur Hypnose<', '>More about hypnosis<', '>Mais sobre a hipnose<'),
    ('<li>Ausgebildete Hypnose-Coach</li>',
     '<li>Trained hypnosis coach</li>',
     '<li>Coach de hipnose com formação</li>'),

    # --- Frage auf der Fragenseite ----------------------------------------
    ('Was ist Hypnose, und verliere ich dabei die Kontrolle?',
     'What is hypnosis, and do I lose control?',
     'O que é a hipnose e perco o controlo?'),
    ('Nein. Hypnose ist ein natürlicher Zustand tiefer Entspannung, in dem die Aufmerksamkeit nach innen gerichtet ist — du kennst ihn vom Tagträumen. Du bleibst jederzeit bei vollem Bewusstsein, kannst antworten und entscheidest selbst, welche Schritte du gehst. Eine Sitzung dauert {{preise.hypnose_dauer}} und kostet {{preise.hypnose}}. Hypnose ersetzt keine ärztliche oder psychotherapeutische Behandlung und beinhaltet keine Heilversprechen. <a href="hypnose.html">Mehr dazu hier.</a>',
     'No. Hypnosis is a natural state of deep relaxation in which your attention is turned inward — you know it from daydreaming. You stay fully conscious throughout, you can answer, and you decide for yourself which steps to take. A session lasts {{preise.hypnose_dauer}} and costs {{preise.hypnose}}. Hypnosis is not a substitute for medical or psychotherapeutic treatment and comes with no promise of cure. <a href="hypnose.html">More about it here.</a>',
     'Não. A hipnose é um estado natural de relaxamento profundo em que a atenção está voltada para dentro — conhece-lo de quando devaneias. Mantens-te sempre em plena consciência, podes responder e és tu que decides que passos dás. Uma sessão dura {{preise.hypnose_dauer}} e custa {{preise.hypnose}}. A hipnose não substitui tratamento médico ou psicoterapêutico e não inclui promessas de cura. <a href="hypnose.html">Sabe mais aqui.</a>'),

    # Der Hinweis steht auch allein unter dem Ablauf.
    ('Hypnose ersetzt keine ärztliche oder psychotherapeutische Behandlung und beinhaltet keine Heilversprechen.',
     'Hypnosis is not a substitute for medical or psychotherapeutic treatment and comes with no promise of cure.',
     'A hipnose não substitui tratamento médico ou psicoterapêutico e não inclui promessas de cura.'),
]


WERTE = [
    ('Hypnose', 'Hypnosis', 'Hipnose'),
    ('90 Minuten · einzeln buchbar', '90 minutes · bookable on its own',
     '90 minutos · reservável em separado'),
    ('60 Minuten', '60 minutes', '60 minutos'),
    ('1 Stunde', '1 hour', '1 hora'),
    ('90 Minuten', '90 minutes', '90 minutos'),
    ('ab 590 €', 'from €590', 'a partir de 590 €'),
    ('5,0', '5.0', '5,0'),
    ('kostenlos', 'free', 'gratuito'),
    # Preise: im Englischen steht das Zeichen vorn und das Tausendertrennzeichen
    # ist ein Komma; Portugiesisch schreibt es wie Deutsch.
    ('120 €', '€120', '120 €'),
    ('110 €', '€110', '110 €'),
    ('90 €', '€90', '90 €'),
    ('150 €', '€150', '150 €'),
    ('360 €', '€360', '360 €'),
    ('720 €', '€720', '720 €'),
    ('1.440 €', '€1,440', '1.440 €'),

    ('Erstgespräch', 'First conversation', 'Primeira conversa'),
    ('30 Minuten · telefonisch oder online', '30 minutes · by phone or online', '30 minutos · por telefone ou online'),
    ('Wir lernen uns kennen, du erzählst mir, worum es geht, und wir schauen gemeinsam, was du brauchst.',
     'We get to know each other, you tell me what it’s about, and we look together at what you need.',
     'Ficamos a conhecer-nos, contas-me do que se trata e vemos juntos do que precisas.'),

    ('Einzelsitzung', 'Single session', 'Sessão individual'),
    ('60 Minuten · vor Ort oder online', '60 minutes · in person or online', '60 minutos · presencial ou online'),
    ('Wenn gerade etwas akut ist und du kurzfristig jemanden brauchst, der mit dir daraufschaut. Ein Termin, ohne dass du dich auf mehr festlegst.',
     'For when something is urgent and you need someone to look at it with you at short notice. One appointment, without committing to more.',
     'Para quando há algo urgente e precisas de alguém que olhe para isso contigo a curto prazo. Uma sessão, sem te comprometeres com mais.'),

    ('Innere Klarheit', 'Inner clarity', 'Clareza interior'),
    ('4 × 60 Minuten', '4 × 60 minutes', '4 × 60 minutos'),

    ('Reflexion und Entwicklung', 'Reflection and development', 'Reflexão e desenvolvimento'),
    ('8 × 60 Minuten', '8 × 60 minutes', '8 × 60 minutos'),

    ('Selbstbestimmte Ausrichtung', 'Finding your own direction', 'Encontrar o teu próprio rumo'),
    ('16 × 60 Minuten', '16 × 60 minutes', '16 × 60 minutos'),

    ('Alle Pakete sind ab dem Kauf zwölf Monate lang einlösbar. Die Termine liegen so, wie es für dich passt.',
     'Every package can be used for twelve months from purchase. Appointments are arranged to suit you.',
     'Todos os pacotes podem ser usados durante doze meses a contar da compra. As sessões são marcadas quando te der jeito.'),

    ('Sie hört nicht nur zu. Sie nimmt einen als ganzen Menschen wahr.',
     'She doesn’t just listen. She sees you as a whole person.',
     'Ela não se limita a ouvir. Vê a pessoa por inteiro.'),
    ('Nico · Google-Rezension', 'Nico · Google review', 'Nico · avaliação no Google'),
    ('Von Anfang an herrschte eine sehr angenehme und ruhige Atmosphäre.',
     'From the very first moment the atmosphere was calm and welcoming.',
     'Desde o primeiro momento houve um ambiente calmo e acolhedor.'),
    ('Von Anfang an angenehm, professionell und gleichzeitig sehr persönlich.',
     'Welcoming and professional from the start, and at the same time very personal.',
     'Acolhedora e profissional desde o início e, ao mesmo tempo, muito pessoal.'),
    ('Themen, die mich schon seit vielen Jahren belastet haben, durfte ich endlich loslassen.',
     'Things that had weighed on me for years, I was finally able to let go of.',
     'Temas que me pesavam há anos pude finalmente largar.'),

    ('Die nächsten Termine stehen noch nicht fest. Wer auf der Liste steht, erfährt es als Erstes — schreib mir einfach, dann melde ich mich, sobald ein Termin steht.',
     'The next dates aren’t fixed yet. People on the list hear first — just write to me and I’ll be in touch as soon as a date is set.',
     'As próximas datas ainda não estão marcadas. Quem está na lista sabe primeiro — escreve-me e eu aviso assim que houver data.'),
]

# Die langen Paket-Beschreibungen stehen ungekürzt in inhalte.json; sie werden
# unten aus der Datei gelesen, damit hier kein Text doppelt gepflegt wird.
PAKET_TEXTE = {
    'Hypnose': (
        'A session in deep relaxation, with your attention turned inward. When it fits is something we decide together.',
        'Uma sessão em relaxamento profundo, com a atenção voltada para dentro. Quando faz sentido, decidimos em conjunto.'),
    'Innere Klarheit': (
        'These four hours aren’t about concepts or techniques. They’re about you arriving back with yourself.',
        'Nestas quatro horas não se trata de conceitos nem de técnicas. Trata-se de voltares a chegar a ti.'),
    'Reflexion und Entwicklung': (
        'Here it gets deeper and clearer at the same time. We look together at what moves you inwardly, what blocks you and what wants to grow.',
        'Aqui tudo se torna ao mesmo tempo mais profundo e mais claro. Olhamos juntos para o que te move por dentro, o que te bloqueia e o que quer crescer.'),
    'Selbstbestimmte Ausrichtung': (
        'This isn’t a process of optimisation. It’s a coming back to yourself. Over time a space opens up in which you can find your own direction.',
        'Isto não é um processo de otimização. É um regresso a ti. Com o tempo abre-se um espaço onde podes encontrar o teu próprio rumo.'),
}

SEITEN = {
    'index': {
        'de': ('Life &amp; Business Coaching in Düsseldorf — Andreia da Costa',
               'Life &amp; Business Coaching in Düsseldorf und online: Einzelcoaching, Finanzcoaching und Retreats. Erstgespräch kostenlos.'),
        'en': ('Life &amp; Business Coaching in Düsseldorf — Andreia da Costa',
               'Life &amp; business coaching in Düsseldorf and online: one-to-one coaching, hypnosis, financial coaching and retreats. First conversation free.'),
        'pt': ('Life &amp; Business Coaching em Düsseldorf — Andreia da Costa',
               'Life &amp; Business Coaching em Düsseldorf e online: sessões individuais, hipnose, coaching financeiro e retiros. Primeira conversa gratuita.'),
    },
    'hnc': {
        'de': ('hnc in Düsseldorf — Körperarbeit mit Andreia da Costa',
               'hnc (human neuro cybrainetics) in Düsseldorf: ruhige, manuelle Arbeit am Nervensystem für alle, bei denen der Weg über den Körper führt.'),
        'en': ('hnc in Düsseldorf — bodywork with Andreia da Costa',
               'hnc (human neuro cybrainetics) in Düsseldorf: quiet, hands-on work with the nervous system, for those whose way in is through the body.'),
        'pt': ('hnc em Düsseldorf — trabalho corporal com Andreia da Costa',
               'hnc (human neuro cybrainetics) em Düsseldorf: trabalho manual e calmo com o sistema nervoso, para quem o caminho passa pelo corpo.'),
    },
    'hypnose': {
        'de': ('Hypnose in Düsseldorf — Andreia da Costa',
               'Hypnose und Regressionshypnose im Coaching in Düsseldorf: ein natürlicher Zustand tiefer Entspannung, in dem Muster sichtbar werden und neue Perspektiven entstehen.'),
        'en': ('Hypnosis in Düsseldorf — Andreia da Costa',
               'Hypnosis and regression hypnosis in coaching in Düsseldorf: a natural state of deep relaxation in which patterns become visible and new perspectives emerge.'),
        'pt': ('Hipnose em Düsseldorf — Andreia da Costa',
               'Hipnose e hipnose de regressão no coaching em Düsseldorf: um estado natural de relaxamento profundo onde os padrões se tornam visíveis e surgem novas perspetivas.'),
    },
    'fragen': {
        'de': ('Fragen und Antworten zum Coaching — Andreia da Costa',
               'Was kostet ein Coaching in Düsseldorf, wie läuft das Erstgespräch ab, worin unterscheidet es sich von Therapie — die häufigsten Fragen, offen beantwortet.'),
        'en': ('Questions and answers about coaching — Andreia da Costa',
               'What does coaching in Düsseldorf cost, how does the first conversation work, how is it different from therapy — the most common questions, answered openly.'),
        'pt': ('Perguntas frequentes sobre coaching — Andreia da Costa',
               'Quanto custa um coaching em Düsseldorf, como é a primeira conversa, em que difere da terapia — as perguntas mais comuns, respondidas às claras.'),
    },
    'finanzcoaching': {
        'de': ('Finanzcoaching in Düsseldorf — Andreia da Costa',
               'Finanzcoaching in Düsseldorf: Überblick schaffen, erste Schritte beim Vermögensaufbau, bestehendes Vermögen ordnen. Keine Anlageberatung.'),
        'en': ('Financial coaching in Düsseldorf — Andreia da Costa',
               'Financial coaching in Düsseldorf: getting an overview, first steps in building wealth, putting what already exists in order. Not investment advice.'),
        'pt': ('Coaching financeiro em Düsseldorf — Andreia da Costa',
               'Coaching financeiro em Düsseldorf: ganhar uma visão geral, primeiros passos na construção de património, pôr em ordem o que já existe. Não é consultoria de investimentos.'),
    },
}

NAMEN = {'de': 'Deutsch', 'en': 'English', 'pt': 'Português'}

# Anführungszeichen: jede Sprache setzt sie anders.
ZITAT = {'en': ['“', '”'], 'pt': ['«', '»']}


def schreibe(code, spalte):
    """spalte: 1 = englisch, 2 = portugiesisch."""
    inhalte = json.load(open(os.path.join(ROOT, 'inhalte.json'), encoding='utf-8'))
    werte = {e[0]: e[spalte] for e in WERTE}
    for p in inhalte['pakete']:
        if p['name'] in PAKET_TEXTE:
            werte[p['text']] = PAKET_TEXTE[p['name']][spalte - 1]
    daten = {
        'code': code,
        'name': NAMEN[code],
        'seiten': {s: {'titel': v[code][0], 'beschreibung': v[code][1]} for s, v in SEITEN.items()},
        'texte': {e[0]: e[spalte] for e in TEXTE},
        'werte': werte,
        'zitat': ZITAT[code],
    }
    ziel = os.path.join(ROOT, 'build', 'sprache-' + code + '.json')
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    with open(ziel, 'w', encoding='utf-8') as f:
        json.dump(daten, f, ensure_ascii=False, indent=2)
    print('geschrieben:', ziel, len(daten['texte']), 'Texte,', len(daten['werte']), 'Werte')


if __name__ == '__main__':
    schreibe('en', 1)
    schreibe('pt', 2)
