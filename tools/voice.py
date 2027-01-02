#!/usr/bin/env python3
"""Make the recorded voice in ../voice from ../words.js.

Voice: Kokoro 82M (Apache 2.0), British teaching voice bf_emma. Sssid's jokes and write-it-down
sentences use bm_fable, kept lower than the teaching voice. Each word is checked by a speech
recogniser, and is re-recorded another way until it is heard correctly. Needs: pip install
kokoro-onnx soundfile sherpa-onnx scipy, node, ffmpeg, and in $TTS: kokoro-v1.0.onnx,
voices-v1.0.bin (kokoro-onnx releases on GitHub) and asr/sherpa-onnx-whisper-small.en
(sherpa-onnx releases on GitHub).

  voice.py make LEVEL_ID...   record sentences and stories for the given levels (or "extra" for the cheers)
  voice.py words LEVEL_ID...  record the single words
  voice.py index              write ../voice.js from what has been recorded
  TEACH=bf_isabella VOICE_OUT=voice/alt voice.py ...   the other teaching voice, without changing the default
"""
import json,os,re,subprocess,sys,numpy as np
from difflib import SequenceMatcher
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);TTS=os.environ.get('TTS','/tmp/tts');VOICE=os.environ.get('TEACH','bf_emma');ALT=VOICE!='bf_emma';OUT=os.path.join(ROOT,os.environ.get('VOICE_OUT','voice/alt' if ALT else 'voice'));WORK=os.path.join(TTS,'out-alt' if ALT else 'out');SR=24000;SID='bm_fable';SID_UP=1.0
# Sssid's jokes: the question, then the answer. The game shows the words from JOKES in words.js.
CHEERS=["Yes!","Brilliant!","You got it!","Woohoo!","Super spelling!","Nailed it!","Nearly!","So close!","Have another go!","Oopsie!","We'll come back to that one.","Golden word!"]
# Lines that a reading voice gets wrong as written. {x} is a sound, in phonetic letters.
SAY={'z0/0':"In walked and jumped, E D sounds like a T. But you still write E D!",'z0/1':"In played and turned, E D sounds like a D.",'z0/2':"In wanted and started, you hear all of it: wanted, started!",'z0/3':"Walked ends like a T, and played ends like a D! Wanted, wanted, count to three!",'z3/0':"In head and ready, E and A sound like the start of egg.",'z3/3':"Head and ready, E A sounds like egg! Eyes on both sides, look and see!",'z4/1':"Suddenly has twin D letters. Suddenly!",'z5/0':"Saturday starts with sat, and has U, R in the middle. Saturday!",'z5/2':"Second ends in O, N, D, even though it sounds like {ˈʌnd}.",'z5/3':"Saturday, U in the middle! Sunday, sun, that is the riddle!",'y4/2':"Just has two sounds at the end, S and T. Say them both.",
'y0/2':"Change one letter, and sad turns into bad, had or sat. Try it!",
'y2/1':"It, in, if, and him, are tiny. Say them fast and spell every sound.",
'y2/2':"Will, and still, end in twins. So write two L's.",
'y4/0':"This sound, {ˈʌ}, is what you say when you get a surprise. {ˈʌ}!",
'y4/3':"{ˈʌ}, {ˈʌ}, up! Mud on my mum! Run for the bus, it is so much fun!",
'y5/0':"The E on the end is silent, but it makes A shout its own name.",
'y5/2':"In place and face, C sits next to E, so it goes soft, like S.",
'y8/0':"Two E's side by side say {ˈiː}, as in need and week.",
'y8/1':"E and A can say {ˈiː} too. The A stays quiet in eat and team.",
'y9/0':"In pool, room and cool, two O's say a long {ˈuː}, like a ghost.",
'y9/1':"In took, they say a short sound, {ˈʊ}, just like in book and look.",
'y10/0':"O and U say {ˈaʊ} in the middle, like you stubbed your toe.",
'y10/1':"O and W say {ˈaʊ} too, often before an N.",
'y10/3':"{ˈaʊ}, {ˈaʊ}, a brown cow in town! Found it, found it, on the ground!",
'z2/3':"{ˈɜː} and {ˈɜː} and {ˈɑː} and {ˈɔː}! Hear that bossy letter roar!",
'z3/1':"Blue ends in U E, and the two of them say {ˈuː}.",
'g0/1':"Some sounds stand so close that they hide. Say frog slowly. Can you hear the R?",'g0/2':"Check the end of the word too. In nest, S and T are both there: {nˈɛsːːt}!",
'g1/0':"S and H are best friends. Together they make one new sound: {ʃːː}! Ship, fish.",'g1/1':"C and H are a little train: {tʃ}, {tʃ}, {tʃ}! Chip, much.",'g1/2':"T and H are cheeky. Poke your tongue out and blow: {θːː}! This, with.",'g1/3':"S H says quiet, C H says {tʃˈuː}, T H pokes its tongue at you!",
'g2/0':"Hill has one short vowel and one L. But L feels lonely at the end.",'g2/3':"Short word, short vowel, F, L, S or Z? Double the end, as easy as can be!",
'g3/0':"Two round eyes, like an owl. It hoots: {ˈuːː}! Moon, food, zoo.",'g3/1':"Sometimes the owl is sleepy and says a short, soft {ˈʊ}: book, look.",'g3/2':"A and R sail a pirate ship. What do pirates say? {ˈɑːːɹ}! Car, star, park.",'g3/3':"{ˈuː} says the owl up in the tree. {ˈɑː} says the pirate out at sea!",
'g4/0':"Heart words have one cheeky bit that does not play fair. In the word the, it is the E.",'g4/1':"In was, W plays fair. But A says {ˈɒ}, and S says {zː}! Those are the heart letters.",
'0/1':"Along comes magic E. It says nothing at all. It just waves its wand.",'0/2':"Zap! The vowel shouts its own name: A! Now cap is cape. Then E goes quiet.",'0/3':"Magic E, quiet as can be, makes the vowel shout its name for me!",
'1/3':"A I in the middle, A Y at the end. Y loves to wave goodbye, my friend!",'2/0':"Two E twins hold hands and squeal: {ˈiːː}! You hear them in sleep.",'2/2':"They sound the same, so make a picture: feet has two E toes, and you eat with E A in your meal.",
'3/2':"Careful! O W can also say {ˈaʊ}, like in cow. Say the word and listen.",'3/3':"O A goes in the middle of the boat. O W blows at the end like snow!",'4/3':"I got home at night! I, G, H, hold on tight!",
'h0/0':"Would and should share a secret ending: O, U, L, D. Oh, you lucky duck!",'h0/1':"In walk and talk, L tiptoes past without making a sound.",'h0/3':"Oh, you lucky duck! Would and should, now you are unstuck!",
'5/0':"Short vowels, like the {ˈa} in back, are tiny and a bit wobbly.",'5/1':"They need bodyguards! After a short vowel, K brings C along: duck, clock, rocket.",'5/2':"And C H brings a T: catch, witch, kitchen. T stands in front to guard the vowel.",'5/3':"Short vowel, stand back! Here come T C H and C K!",
'6/3':"J will never end a word, so G E and D G E take the third!",'7/0':"C is tough. It says {kˈʌ}, like in cat and cup.",'7/2':"It hisses like Sid! {sːː}: city, race, fancy.",'7/3':"If C sees E, I or Y, it goes {sːː}, like a snake sliding by!",
'8/0':"P pops: {pˈʌ}! H puffs: {hˈʌ}! Together on the phone they are far too noisy.",'8/1':"{ʃːː}! So they whisper with their teeth on their lips: {fːː}. Try it!",'8/2':"They came from Greece long, long ago. Lots of P H words did: photo, dolphin, elephant.",'8/3':"P and H on the phone all day, {fː} {fː} {fː} is all they say!",
'9/0':"A thousand years ago these words began H W. People blew out a puff of air: {hwˈɒt}!",'9/3':"What? When? Where? Why? W H words ask as they whoosh on by!",
'h1/0':"In other, mother, brother and nothing, O pretends to be {ˈʌ}.",'h1/1':"In door, floor and poor, two O's stand with R and say or.",'h1/2':"In move it says {ˈuː}. In both it says its own name. O loves dressing up!",
'10/0':"Long ago people really said the K: {kənˈiː}, {kənˈaɪt}! It was hard work.",'11/2':"To catch them, say it the silly way in your head: {wəɹˈaɪt}, {lˈambə}, {klˈaɪmbə}!",'11/3':"W hides before the R. B hides after M. {ʃːː}, don't tell on them!",
'12/0':"Say little. The end sounds like {ˈəl}. But you will not find a U there!",'12/3':"L stands tall like a candle, and E is the little handle!",'13/0':"Hop has a short vowel and one letter after it. Now {ˈɪŋ} wants to join.",'13/1':"Careful! With one P it says hoping. That is wishing, not jumping!",
'14/0':"Make has a quiet E on the end, sitting in the last seat.",'14/1':"Here comes {ˈɪŋ}. That is my seat! There is no room for two vowels.",'14/2':"So E packs its bags and leaves. Make, making. It goes for E D, E R, E S T and Y too.",'14/3':"When {ˈɪŋ} comes in, E goes out the door!",

'15/1':"Then E S pushes in behind it. Y is not last any more, and it is not happy!",'15/2':"So Y puts on a disguise and turns into I: baby, babies. Cry, cried. Happy, happier.",'15/3':"Y says bye and changes to I!",
'16/1':"It makes A say {ˈɒ}! We write want, but we say {wˈɒnt}. Wash, watch, swan.",'16/2':"It makes O R say {ˈɜː}! Word, work, world, worm.",'16/3':"W is a bossy bird: A says {ˈɒ}, and O R says {ˈɜː}, like in word!",
'17/2':"The second too has too many O's. It means as well, or too much. Two, the number, has a silent W.",'18/1':"Pop! The O gets squashed out. Now there is a gap.",'19/1':"A friend is with you to the end. See the word end, in friend?",'19/2':"Laugh is a wild one. Use the first letters: Laugh And You Get Happy!",
'n0/0':"The word I is always tall. It stands up straight because it is so proud.",'n0/1':"In the word is, the letter S puts on a bee suit. It buzzes like this: {zːː}!",'n0/2':"In the word of, the letter F sounds like a V: {vːː}. Sneaky little F!",'n0/3':"Is and his and as and has, all of them buzz with a Z like jazz!",
'n1/2':"In my, the letter Y dresses up and pretends to be I.",'n1/3':"He, she, we and me, last in line and shouting E!",
'n2/0':"C and K are best mates. They make the same sound, so they share it.",'n2/3':"Quick, quick, C and K stick! Back and sock and duck and kick!",
'n4/0':"Two E's sit side by side and squeal together: bee, see, tree!",'n4/1':"In each and please, the E squeals and the A stays quiet.",'n4/2':"In these, the last E is magic. It sleeps while the first E shouts.",'n4/3':"Three bees in a tree, and every one of them says E!",
'n5/0':"At the end of a longer word, Y smiles and says E. Happy, silly, baby!",'n5/1':"When A stands in front, A does the talking and Y just waves. Day, say!",'n5/2':"In every, the middle E is so quiet that you may not hear it at all.",'n5/3':"Happy, silly, every day, Y at the end comes out to play!",
'n3/0':"Next to two L's, the letter A rolls into a ball. All, call, fall!",'n3/1':"O and R make that same sound: for. Sometimes E tags along, and says nothing: more.",'n3/2':"A and W can do it too. I saw a saw!",'n3/3':"All the balls fall off the wall, A and two L's, and that is all!",
'n6/0':"Magic E is back! It taps the vowel and says nothing. Cake, home, time.",'n6/1':"In open, over and hello, the O is brave enough to shout with no magic at all.",'n6/3':"Take the cake and bake it at home, magic E lets the vowel moan!",
'n7/0':"O and W yelp together, like when you stub your toe: now, down, meow!",'n7/1':"O and U yelp the very same way: out, our, house. They like the middle or the start.",'n7/2':"And O with Y shouts {ˈɔɪ}, like a toy for a boy!",'n7/3':"{ˈaʊ}, said the cow, I bumped my snout! Now we are down, and now we are out!",
'n8/0':"E and R purr like a cat: her, were.",'n8/3':"Sister, ladder, panther, purr! At the end it is often E R!",
'n9/0':"S and T stick like glue at the end: fast, last. Say them both!",'n9/1':"In asked, you may only hear a T at the end, but it is written E D.",'n9/2':"In find and kind, the letter I shouts its own name, all because of N and D.",
'n11/0':"Names, titles and days start with a tall letter. Mister, Missus, Monday, Thursday!",'n11/1':"I am squashes up into one short word: I'm. The tiny mark shows where the A fell out.",
'n10/0':"Say has a rhyme in day. But says will not rhyme with days. It says {sˈɛz}!",'n10/1':"Gone, done, love and none all end in E, but the E has no magic. It is just resting.",'n10/2':"Eight hides G and H in the middle, and they never make a peep.",
'n12/0':"In school, the H hides and does nothing at all. What a lazy student!",'n12/1':"In knew, K is silent. {ʃːː}! It knew, but it did not tell.",
'e0/2':"When all joins another word, it drops one L to fit in. Almost, already, alright.",
'e2/0':"In build, U hides behind B. It holds the ladder and does not make a sound.",'e2/2':"In young and touch, O sits quiet and U does the talking.",'e2/3':"U and I build it, U and Y buy it! Say them out loud and give them a try, it is worth it!",
'e1/1':"In tough, rough and enough, G and H blow out an F sound.",'e1/2':"In bought, caught and thought, G and H say nothing at all.",'e1/3':"Tough and rough and quite enough, G and H can huff and puff!",
'e3/0':"In month, above and among, O sounds just like the {ˈʌ} in up.",'e3/2':"In whose, whom and lose, O says {ˈuː}, like an owl.",
'e4/0':"True gives up its E to make truly and truth. Goodbye, E!",'e4/2':"Until drops an L when it joins up. Till has two, but until has only one.",'e4/3':"There is a lie in believe, it is true! Truly has dropped its E for you!",
'e5/0':"Long words look scary. So chop them into bites: {ɹˈiː}, {mˈɛm}, {bˈə}.",'e5/1':"Say it the silly way in your head: {wˈɛd}, {nˈɛz}, {dˈeɪ}! Now you will never forget the D.",'e5/2':"February has a shy R in the middle. Say it slowly: {fˈɛb}, {ɹˈuː}, {ˈɛəɹi}.",
'e6/0':"In guess, U is a silent guard. It stands behind G to keep it tough.",'e6/1':"In honest and honour, H hides at the very front and holds its breath.",'e6/2':"In answer, W is crouching in the middle. Nobody hears it!",'e6/3':"U hides in guess, H hides in honest too. Look for the letters that hide from you!",
'e7/0':"An island is land with water all around it. The S was dropped in the sea, so nobody hears it.",'e7/1':"Some words came from Greece. There, C H says {kˈʌ}: character!",'e7/2':"And some words came from France. There, C H whispers {ʃːː}: machine!",'e7/3':"C H can say {kˈʌ}, C H can say {ʃː}! Words from far lands bring sounds that are fresh!",
'e8/2':"In height, weight and straight, G and H sit in silence near the end.",
'h2/0':"There is an ear hiding in your heart. Can you see it? You need ear to learn early too.",'h2/2':"In busy, U says {ˈɪ}. Say it the silly way in your head, {bˈʌsi}, and you will never forget. Business starts the same way.",
'v9/0':"Ice is a thing, and advice is a thing. {ədvˈaɪz}, with an S, is what you do.",'x0/0':"Give and {lˈɪv} look like magic E words. But this E is fast asleep, so the I stays short.",'x0/3':"Give and {lˈɪv} have a sleepy E. Push and pull and full make three!",'x0/1':"In push, pull and full, the letter U says {ˈʊ}, like in book.",'x1/2':"Here, {tˈeə} rhymes with bear, pear and wear. Please do not {tˈeə} the bear!",
't1/0':"{ɹˈiː} means again, or back. Refill the cup. Replay the song. Return the book.",'t1/3':"{ɹˈiː} means again and mis means wrong. {pɹˈiː} comes before, so sing it along!",'t2/0':"Careful means full of care. But at the end of a word, full drops an L.",
't3/0':"L Y tells you how. How did the snail move? Slowly! Just stick L Y on the end.",'t3/3':"How did it happen? L Y will tell! Quickly, slowly, loudly, as well!",'t4/3':"A W at the end when you yawn on the lawn. A U in the middle from dusk until dawn!",'t5/3':"O I in the middle makes all the noise. O Y at the end like toys and boys!",
't6/3':"Chew with E W and glue with U E. Fruit wears a suit and sails off to sea!",'t7/2':"In person, perfect and perfume, it is E R. All three start with P E R.",'t7/3':"The nurse in the shirt saw a person first. U R, I R, E R, and a very loud burp!",'t8/3':"A bear on the stairs would give you a scare. A I R, A R E, E A R, they all say air!",
't11/2':"Two are rebels. In grey and obey, E Y says {ˈeɪ}.",'t13/0':"Sugar and sure are the only two everyday words where a plain S says {ʃːː} at the start.",'t13/1':"Quiet has two beats: {kwˈaɪ}, {ˈət}. Quite has one, and it ends like bite.",'t13/2':"{bˈaɪ} means two and cycle means wheel. A bicycle has two wheels.",
'f0/2':"Question is a rebel. After an S, the ending says {tʃˈən}.",'f3/0':"Say picture. The end sounds like {tʃˈə}, but it is spelt T U R E. Picture, nature, future.",'f3/2':"Say {pˈɪk}, {tʃˈə}, not pitcher. A pitcher holds lemonade. A picture holds a C!",'f7/0':"{jˈuːni} means one. A unicorn has one horn. A uniform is one form for everyone.",
'f7/1':"{tɹˈaɪ} means three. A triangle has three angles and a tricycle has three wheels.",'f7/3':"{jˈuːni} is one and {tɹˈaɪ} is three. Octo is eight, as you can see!",'f9/2':"Words from French use C H for {ʃːː}. Chef, parachute, moustache.",'f9/3':"Greek says {kˈə} in chaos and choir. French says {ʃːː}, like a chef by the fire!",
'f11/0':"Say begin. The loud part is at the end: {bɪ}, {ɡˈɪn}. So double the N. Beginning!",'f11/1':"Say open. The loud part is at the start: {ˈəʊ}, {pən}. So leave it alone. Opening!",'f12/1':"Daughter, naughty and taught all share A U G H T. It says {ˈɔːt}.",'f13/0':"There is a rat in separate! {sˈɛp}, a rat, E. Once you see it, you cannot forget it.",
'f13/1':"Probably is probable with a Y. Say all three beats: {pɹˈɒb}, {ˈəb}, {lˈi}.",'v0/1':"Take {ˈɪbəl} off horrible and you get {hˈɒɹ}. That is not a word! So it takes {ˈɪbəl}.",'v0/3':"If the whole word stands on its own, it is able. If only a piece is left, it is probably {ˈɪbəl}!",'v1/0':"You cannot hear the difference between A N T and E N T at the end of a word. So use its family.",
'v2/0':"These say {ʃˈəl}. After a vowel it is usually C I A L. Social, official.",'v2/2':"And these say {ʃˈəs}. If the family word has C E, use C. Space, spacious. If it has T I O N, use T. Caution, cautious.",'v3/2':"{bˈaɪəʊ} is life and {ˈɒlədʒi} is the study of. Biology! {dʒˈiːəʊ} is Earth, so what is geology?",
'v7/0':"Kangaroo comes from {ɡˈuːɡuː jˈɪmɪdɪə}, a language of north Queensland. Sailors on the Endeavour wrote it down in 1770.",'v7/1':"Koala, wombat and boomerang come from {dˈɑːɹʊɡ}, the language of the Sydney area.",'v12/1':"{ɪfˈaɪ} means to make. Terrify: make terror. Magnify: make big. Classify: put into a class.",
'v12/2':"Recognise hides a G that lazy talkers skip. Say it properly: {ɹˈɛk}, {ˈəɡ}, {nˈaɪz}.",'v12/3':"Add {ˈaɪz}, add {ɪfˈaɪ}, add {ˈeɪt}, and then a naming word does things again!",'v13/2':"A secretary once kept secrets. Secret plus A R Y! That is how you remember it.",
'v14/2':"Who sits in parliament? Liam does! {pˈɑː}, Liam, {mˈənt}.",'v15/2':"Conscience has science inside it. {kˈɒn}, science. Conscious keeps the S C I too."}
LV_JOKES=json.loads(subprocess.check_output(['node','-e',"eval(require('fs').readFileSync('words.js','utf8')+';console.log(JSON.stringify(JOKES))')"],cwd=ROOT))
# The silly lines of Say it with Sssid. Single sounds are never made here: they are real recordings, see tools/sounds.py.
LINES={k:re.sub(r'[\[\]]','',t) for k,t in json.loads(subprocess.check_output(['node','-e',"eval(require('fs').readFileSync('speech.js','utf8')+';console.log(JSON.stringify(Object.fromEntries(Object.entries(SPEECH).map(([k,d])=>[k,d.line]))))')"],cwd=ROOT)).items()}
# What went wrong in a try, from LINES_WHY in why.js
WHYS=json.loads(subprocess.check_output(['node','-e',"const s=require('fs').readFileSync('why.js','utf8');eval('var L='+/const LINES_WHY=(\\{[^}]*\\})/.exec(s)[1]);console.log(JSON.stringify(L).replace(/\u2019/g,String.fromCharCode(39)))"],cwd=ROOT))
CASES=json.loads(subprocess.check_output(['node','-e',"const s=require('fs').readFileSync('sleuth.js','utf8'),a=s.indexOf('const CASES='),b=s.indexOf('/* parts that go in front');eval(s.slice(a,b).replace('const CASES','var CASES'));console.log(JSON.stringify(CASES))"],cwd=ROOT))
# Jokes that need other letters to be said well
JSAY={"Hissss-tory!":"Hiss history!","A pie-thon!":"A python!","A boa constructor!":"A boa constructor!","A fsh!":"Fsh!","The word wrong!":"The word wrong!","A dino-snore!":"A dino snore!","An impasta!":"An impasta!","Igloos it together!":"Igloos it together!","Neptunes!":"Nep tunes!"}
LV=json.loads(subprocess.check_output(['node','-e',"eval(require('fs').readFileSync('words.js','utf8')+';console.log(JSON.stringify(LEVELS.map(l=>({id:l.id,w:l.w.map(x=>[x.w,x.s]),b:[...l.beats.map(b=>b[1]),l.chant]}))))')"],cwd=ROOT))
# The sentences of Write it down
SILLY=re.search(r'const SILLY=`([^`]*)`',open(f'{ROOT}/write.js').read()).group(1).split('\n')
def setup():
    global K,ASR
    from kokoro_onnx import Kokoro;import sherpa_onnx as so
    K=Kokoro(f'{TTS}/kokoro-v1.0.onnx',f'{TTS}/voices-v1.0.bin');d=f'{TTS}/asr/sherpa-onnx-whisper-small.en/small.en-'
    ASR=so.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',num_threads=1)
READ={'Mr':'Mister','Mrs':'Missus','meow':'miaow','miaow':'miaow'}  # how to say words that the voice would spell out
# British BATH and START vowels: the en-gb phonemiser still gives some of these a short American A.
BRIT={'class':'clahss','grass':'grahss','after':'ahfter','fast':'fahst','last':'lahst','ask':'ahsk','asked':'ahsked',
 'laugh':'larf','laughter':'lahfter','dance':'dahnce','danced':'dahnced','aunt':'arnt','answer':'ahnswer','castle':'cahstle',
 'forecast':'forcahst','passed':'pahst','past':'pahst','plant':'plahnt','path':'pahth','bath':'bahth','example':'exahmple',
 'giraffe':'jirahf','moustache':'mustaash'}
LONE={'live':'liv','read':'reed','use':'yooze','tear':'tair,','aunt':'arnt','meow':'miaow','gnaw':'naw'}  # on their own, these would be said the other way
def read(t):
    t=re.sub(r'\b(Mr|Mrs|meow|miaow)\b',lambda m:READ[m[0]],t)
    t=re.sub(r'\b('+'|'.join(sorted(BRIT,key=len,reverse=True))+r')\b',lambda m:BRIT[m[0].lower()],t,flags=re.I)
    t=re.sub(r'\bUse\b','Yooz',t);t=re.sub(r'\buse\b','yooz',t)
    t=re.sub(r'\bI read\b','I red',t);t=re.sub(r'\bteacher read\b','teacher red',t,flags=re.I)
    return t
beats=lambda w:len(re.findall('[aɪʊəɛɒʌɜɑɔæiueɐoᵊ]+',ph(w))) if w else 0
def ph(t):return K.tokenizer.phonemize(t,'en-gb')
def lift(a,up):
    if abs(up-1)<1e-3:return a.astype(np.float32)
    from scipy.signal import resample
    return resample(a,max(1,int(len(a)/up))).astype(np.float32)
def talk(t,speed,voice=VOICE,up=1):
    t=read(t)
    t=re.sub(r'(?<![\w-])[a-z](?:-[a-z])+(?![\w-])',lambda m:m[0].upper().replace('-',' '),t)  # t-i-o-n is spelt out: T I O N
    if '{' in t:t=' '.join(p[1:-1] if p[0]=='{' else ph(p) if re.search(r'\w',p) else p.strip() for p in re.split(r'(\{[^}]+\})',t) if p.strip());t=re.sub(r'\s+([,.!?:;])',r'\1',t);a,_=K.create(t,voice=voice,speed=speed,is_phonemes=True)
    else:a,_=K.create(t,voice=voice,speed=speed,lang='en-gb')
    w='' if t.rstrip(' .!?"').endswith('}') else re.findall(r"[\w']+",t)[-1]
    a=finish(a,w,.2) if w and beats(w)==1 and w[-1:] in 'bdgkpt' else a  # elsewhere the dip could be the middle of a word, or the gap before it
    return tidy(lift(a,up))
def sssid(t,speed):
    """Sssid's own speaking voice. Pitch stays at SID_UP so he sits below the teaching voice."""
    return talk(JSAY.get(t,t),speed,SID,SID_UP)
def tidy(a):
    e=np.convolve(np.abs(a),np.ones(240)/240,'same');k=np.where(e>.006)[0]
    if not len(k):return a
    a=a[max(0,k[0]-700):k[-1]+1500].copy();n=240;a[:n]*=np.linspace(0,1,n);a[-n:]*=np.linspace(1,0,n)
    v=np.abs(a);r=np.sqrt(np.mean(a[v>.02]**2));return np.tanh(a*(.13/r)*1.05)
def listen(a):
    s=ASR.create_stream();s.accept_waveform(SR,np.concatenate([np.zeros(6000),a,np.zeros(9000)]).astype(np.float32));ASR.decode_stream(s);return s.result.text.strip()
flat=lambda t:re.sub(r"[^a-z ]",'',t.lower().replace('-',' ')).strip()
ALIAS={**LONE,**{v:k for k,v in BRIT.items()},'mr':'mister','mrs':'missus','a clock':'oclock','meow':'miaow','yooz':'use','yooze':'use','tair':'tear'}  # other ways the recogniser writes a right answer
def same(a,b):
    a='three' if a.strip(' .')=='3' else flat(a);a,b=ALIAS.get(a,a),flat(b);z=lambda t:re.sub(r'[ˈˌː ]','',ph(t));return a==b or z(a)==z(b)
close=lambda a,b:SequenceMatcher(None,flat(a),b).ratio()
def write(name,clips):subprocess.run(['ffmpeg','-loglevel','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','64k',f'{OUT}/{name}.mp3'],input=np.concatenate(clips).astype(np.float32).tobytes(),check=True)
def putter(clips):
    clips.append(np.zeros(int(.4*SR)))
    def put(a):t=sum(map(len,clips))/SR;clips.extend([a,np.zeros(int(.3*SR))]);return [round(t,3),round(len(a)/SR,3)]
    return put
def finish(a,w,most=.34):
    """It also adds a stray sound after many words ("froggy" for frog). Find the last dip near the end and stop there,
    or just after the little puff of a final p, b, t, d, k or g."""
    e=np.convolve(np.abs(a),np.ones(360)/360,'same');end=np.where(e>.006)[0][-1];last=re.sub(r'[^a-zŋʃʒðθəɪɛɒʌʊɜɑɔæɹɡ]','',ph(w))[-2:]
    if last=='ks':return a  # the gap inside x looks like the end of the word
    lo,hi=int(max(end-most*SR,end*.55)),int(end-.035*SR);m=lo+int(np.argmin(e[lo:hi]))
    if e[m:].max()<max(.012,1.7*e[m]):return a
    if last[-1:] in 'szfvʃθ':  # a real final s or f is a hiss, with little sound below 1 kHz
        F=np.abs(np.fft.rfft(a[m:end]))**2;f=np.fft.rfftfreq(end-m,1/SR)
        if F[(f>90)&(f<1000)].sum()<.5*F.sum():return a
    cut=m+int((.15 if last=='tʃ' else .09 if last=='dʒ' else .085 if last[-1:] in 'ptk' else .06 if last[-1:] in 'bdɡg' else 0)*SR);a=a[:cut].copy();n=min(len(a),int(.035*SR));a[-n:]*=np.linspace(1,0,n)**1.5;return a
ENDS={}
def alone(w,lead,speed):
    """One word on its own. Asked for a single word, this voice adds a stray "uh" in front, so let it say a short
    lead-in as well and cut the word off at the quietest moment between the two."""
    said=w
    a,_=K.create(f'{lead} {said}.',voice=VOICE,speed=speed,lang='en-gb');e=np.convolve(np.abs(a),np.ones(480)/480,'same');end=np.where(e>.006)[0][-1]
    if (lead,speed) not in ENDS:b,_=K.create(lead,voice=VOICE,speed=speed,lang='en-gb');ENDS[lead,speed]=np.where(np.convolve(np.abs(b),np.ones(480)/480,'same')>.006)[0][-1]
    n=ENDS[lead,speed]
    lo,hi=int(max(n-.4*SR,0)),int(min(n+.3*SR,end-.22*SR));z=np.where(e[lo:hi]<.01)[0];k=int(z[0]) if len(z) else int(np.argmin(e[lo:hi]));cut=lo+k+int(np.argmin(e[lo+k:min(hi,lo+k+1400)]));return tidy(finish(a[cut:],w)),float(e[cut])
def tries(w):
    """One word said several ways, the best first: heard right by the recogniser, then the cleanest cut."""
    got=[]
    for lead,sp in(('Here is the next one...',.85),('Here is the next one:',.85),('Say it now...',.85),('Here is the next one...',.75),('Try this one!',.8),('Here we go...',.8),('Your word is...',.9),('Listen for this one...',.8)):
        v=LONE.get(w,read(w));a0,q=alone(v,lead,sp);ok=False
        for cut in(0,.08,.12,.16)+((.2,.24) if v[-1:]=='x' else ()):  # a long soft ending can sound like an extra syllable
            a=a0[:len(a0)-int(cut*SR)].copy();a[-700:]*=np.linspace(1,0,700);h=listen(a);ok=same(h,w) or same(h,v);got.append((not ok,-close(h,w),q,a,h))
            if ok or len(a)<.4*SR:break
        if ok and q<.02:break
    got.sort(key=lambda g:g[:3]);return got
def words(ids):
    """The words of each level, in voice/LEVELw.mp3."""
    setup();os.makedirs(OUT,exist_ok=True);os.makedirs(WORK,exist_ok=True)
    for i in ids:
        clips=[];put=putter(clips);idx={};bad=[]
        for w,_ in next(l for l in LV if l['id']==i)['w']:
            got=tries(w)
            idx[w]=put(got[0][3])
            if got[0][0]:bad.append([w,[g[4] for g in got]])
        write(i+'w',clips);json.dump(idx,open(f'{WORK}/{i}w.json','w'));json.dump(bad,open(f'{WORK}/{i}w.bad','w'),ensure_ascii=False)
def make(ids):
    """The sentences and story lines of each level, in voice/LEVEL.mp3."""
    setup();os.makedirs(OUT,exist_ok=True);os.makedirs(WORK,exist_ok=True)
    for i in ids:
        clips=[];put=putter(clips);idx={};bad=[]
        if i=='jokes':
            idx['j']=[]
            for q,a in LV_JOKES:
                for t in (q,a):b=sssid(t,.84);idx['j'].append(put(b));bad.append([t,listen(b)])
        elif i=='lines':
            idx['l']={}
            for k,t in LINES.items():b=talk(t,.80);idx['l'][k]=put(b);bad.append([t,listen(b)])
        elif i=='silly':
            idx['s']=[]
            for t in SILLY:
                b=sssid(t,.80);h=listen(b)
                for sp in (.76,.84,.88,.72):
                    if same(h,t):break
                    b2=sssid(t,sp);h2=listen(b2)
                    if same(h2,t):b,h=b2,h2
                idx['s'].append(put(b))
                if not same(h,t):bad.append([t,h])
        elif i=='why':
            idx['l']={}
            for k,t in WHYS.items():b=talk(t,.86);idx['l'][k]=put(b);bad.append([t,listen(b)])
        elif re.match('case\\d',i):  # Word detective: a clue and then its word, for a quarter of the cases
            for n,c in enumerate(CASES):
                if n%4!=int(i[4]):continue
                idx[c['r']]={}
                for o in c['w']:
                    b=talk(o['clue'],.86);bad.append([o['clue'],listen(b)]);got=tries(o['w'])
                    idx[c['r']][o['w']]=[put(b),put(got[0][3])]
                    if got[0][0]:bad.append(['WORD '+o['w'],[g[4] for g in got]])
        elif i=='extra':idx['c']=[put(talk(t,.92)) for t in CHEERS]
        else:
            l=next(l for l in LV if l['id']==i);idx['w']={}
            for w,s in l['w']:
                full=read(s.replace('___',w));b=talk(full,.84);h=listen(b)
                if not same(h,full) and not same(h,s.replace('___',w)):
                    for sp,cut in((.78,0),(.84,1),(.78,1),(.90,0),(.90,1),(.94,0),(.80,0),(.80,1)):  # cut: trim a stray hiss after the last word
                        b2=talk(full,sp);b2=tidy(finish(b2,re.findall(r"[\w']+",full)[-1],.2)) if cut else b2;h2=listen(b2)
                        if same(h2,full) or same(h2,s.replace('___',w)):b=b2;break
                    else:bad.append([full,h])
                idx['w'][w]=put(b)
            idx['b']=[]
            for j,t in enumerate(l['b']):a=talk(SAY.get(f'{i}/{j}',t),.86);idx['b'].append(put(a));bad.append([t,listen(a)])
        write(i,clips);json.dump(idx,open(f'{WORK}/{i}.json','w'));json.dump(bad,open(f'{WORK}/{i}.bad','w'),ensure_ascii=False)
def check(ws):
    """Try single words and print what the recogniser hears."""
    setup()
    for w in ws:
        for lead,sp in(('Here is the next one...',.85),('Say it now...',.85)):a,q=alone(LONE.get(w,read(w)),lead,sp);print(w,'=>',listen(a),round(len(a)/SR,2))
def index():
    d={}
    for i in [l['id'] for l in LV]+(['extra','lines','why'] if ALT else ['extra','jokes','lines','why','silly','sfx']):
        if not os.path.exists(f'{WORK}/{i}.json'):print('missing',i);continue
        d[i]=json.load(open(f'{WORK}/{i}.json'));p=f'{WORK}/{i}w.json'
        if 'w' in d[i]:
            one=json.load(open(p)) if os.path.exists(p) else print('missing words',i) or {}
            d[i]['w']={w:one.get(w,[])+c[-2:] for w,c in d[i]['w'].items()}
    d['cases']={}
    for f in range(4):
        q=f'{WORK}/case{f}.json'
        if os.path.exists(q):
            for r,v in json.load(open(q)).items():d['cases'][r]={'f':f,**v}
    if ALT:
        open(f'{ROOT}/voice-alt.js','w').write("/* Made by tools/voice.py. Alternate teaching voice bf_isabella. Same layout as voice.js, for the teaching clips only. */\nconst VOICE_ALT="+json.dumps(d,separators=(',',':'))+";\n")
        return
    old=json.loads(open(f'{ROOT}/voice.js').read().split('const VOICE=',1)[1].strip().rstrip(';'))
    if 'snd' in old:d['snd']=old['snd']  # tools/sounds.py looks after these
    open(f'{ROOT}/voice.js','w').write("/* Made by tools/voice.py. Where each clip starts and how long it is, in seconds.\n   w: word start and length in voice/LEVELw.mp3, sentence start and length in voice/LEVEL.mp3. b: story lines. c: cheers. j: jokes, question then answer, in Sssid's voice. s: write-it-down sentences, in Sssid's voice. sfx: sound effects by name. */\nconst VOICE="+json.dumps(d,separators=(',',':'))+";\n")
if __name__=='__main__':
    os.makedirs(WORK,exist_ok=True);os.makedirs(OUT,exist_ok=True);cmd,ids=sys.argv[1],sys.argv[2:];dict(check=lambda:check(ids),make=lambda:make(ids),words=lambda:words(ids),index=index)[cmd]()
