# Forty Thousand Years of Mail: write the eight letters

An interactive story told in letters. The player reads each one in the writer's cabin, and between letters watches the place they are both heading for grow forty thousand years older.

The person this is for loved the pictures, the sound and the ideas, and said the words sounded "decently but not perfectly translated from another language", and "almost eloquent but slightly over the line into 'huh'". They want a native English speaker, and they want each speaker to be a particular person. You wrote another chapter for them in natural, talky English and they approved it.

How to write it:

- Before each line, imagine this person really saying or writing it, then put that down. Use contractions and the joined-up, slightly untidy sentences people use.
- If a fact matters, say it straight. No riddles, no sayings, no clever remark stuck on the end.
- Don't make the reader work out what "it" or "that" or "one" refers to.
- Don't fall into a habit. Vary how things begin and end. Go easy on "honestly", "mind you", "anyway" and question tags.
- Be funny through what people do. Plenty of lines need no joke.
- No dashes as punctuation and no "...".
- Test each line twice: would a real person say this, and could only this one have said it?

- The reader is American. Avoid British words that would stop an American: lift, cross, fortnight, supper, sums, "the set", "I was sat". Don't force American slang on them either.
- They have the length they need. 50 to 280 words each.

## The people

**Dov** is 34 at the start. Easy company, disorganised, always late, can fix things with his hands. He writes the way he talks, wandering off and coming back. When he's hiding something he gets breezy, and he's a hopeless liar. He adores Ines, and they'd only been together four years. As he ages he gets slower and plainer, and funnier about himself.

**Ines** is 31 at the start. A surveyor. Exact, quick, impatient, and very funny when she's angry. She checks everything twice. She shows love by being practical. When she is hurt her sentences get short. She'd never write anything sentimental, so when she nearly does it matters.

## What happens

They were moving together to a new colony called Farrow, 40,000 light years away. Ines boarded the 4 o'clock ship, the Mill Road. Dov missed it, because he had gone back for her lemon tree, and caught the 4.30 ship, the Quarry Road. He tells her he was late for a good reason and won't say what. He has the tree in his cabin. The player can see it in every one of his scenes, so the player is in on the secret and Ines isn't. She had left the tree for a neighbour, Mrs Ashby.

Both ships go at almost the speed of light, but hers is a tiny bit faster. That close to light speed, a tiny bit makes a huge difference to how fast time passes aboard. For Ines the trip takes 25 years. For Dov it takes 74. So his clock runs three times as long as hers, and every letter takes years to catch up with the other ship.

Numbers that can't change:
- What she writes at her year t, he reads at his year 3t. What he writes at his year t, she reads at her year 3t plus 67 days.
- She'll be 56 when she lands. He'll be 108.
- She writes four letters in all. He writes four long ones, plus a short one every Sunday from his second letter on.
- On board they can watch Farrow on a screen in the lounge, sped up. He sees three of its years go by each day, and she sees nine.
- She docks first. He docks 22 days after her. The ships left half an hour apart, but hers has been pulling ahead for 40,000 light years, and that comes to 22 days. When she stops moving, 66 years of his Sunday letters catch up with her in those 22 days.
- Her last letter is written the day she lands. It reaches him half an hour before he docks.

## The letters, one by one

Keep what happens in each. Fix these:
- dov1 must make it plain that these are two spaceships, that they are both going to Farrow to start a new life, how far it is, and that he missed hers. He thinks he's half an hour behind her and that's all.
- ines1 must explain the trouble so that anybody can follow it: her ship is slightly faster, so his letter took 68 days to reach her; time runs differently on the two ships; she'll be 56 and he'll be 108. Give at most one sum. Make it clear she has spent 68 days thinking he'd dumped her.
- dov2: he could have slept the whole way and arrived at 34, and gave that up because somebody aboard needs him every day. (It's the tree. Ines will think it's a person.) He'll write every Sunday.
- ines2: she thinks he's met someone. She lets him go, and it costs her.
- dov3: he admits that it isn't a person, and still won't say what it is. He's working as a plasterer, runs a choir though he can't sing, and has met Ruth, who runs the boilers. The tree isn't well, and he doesn't say so, but he asks an odd innocent question about something going yellow.
- ines3: she has read all the Sundays and has very nearly guessed. She answers the yellow leaves question, pretending it's about nothing in particular. She has also learned that there's no such thing as "right now" between two ships like theirs, and has decided that "now" is whenever she opens one of his letters. Say that so that it lands at first reading.
- dov4: he's 85. Ruth has died after forty-three years together. He loved her, he doesn't regret it, and he still wishes he'd run for the ship. He warns Ines about the avalanche of Sundays. He nearly gives away the tree.
- ines4: she's 56, on the platform at Farrow. She says outright that she knows he missed the ship because he went back for her tree, and how she knows: he kept telling her the tree was fine, when he should have had no way of knowing. She's got them a table, which answers his first letter. She says when he's due and why. Short. This one has to break your heart without trying to.

These lines already work. Keep them, or nearly:
- "I don't sing, I count them in." and Ruth not eating his pastry
- "I'm telling you because everybody here is being sorry at me, and I thought you'd just say something."
- "I wouldn't give any of that back. I still wish I'd run."
- "It was your heart. It was very quick. I gave a short speech." (her answer when he asks what she told people he'd died of)
- "You great lump."
- "I've got us a table."

## The letters as they are now

export const LETTERS = {
  dov1: { by: 'Dov', to: 'Ines', at: 0.0008, when: 'His first evening aboard', text:
`Ines,

I’m on the next one. Don’t be cross. I got to the top of the lift as your doors shut, and stood there waving at what turned out to be the wrong window, and then a very nice man at the desk put me on the Quarry Road, which left half an hour after you. Same line, same place at the other end. I asked if it was as quick as yours and he said both ships do the speed of light, near enough.

So I’m half an hour behind you. Get us a table.

I’ve got a cabin to myself with one round window at the front. There’s a single light in it, straight ahead, about the colour of the lamp in your mother’s hall. I asked the steward which star it was and she said it isn’t one. We’re going so fast that the whole sky has slid round to the front and piled up in one spot, and what I’m looking at is the glow left over from the start of the universe. I said it was very good for reading by.

I’ll explain about being late when I see you. It’s a good reason. You’ll be annoyed.

Supper was some kind of pie.

Dov` },

  ines1: { by: 'Ines', to: 'Dov', at: 0.187, when: 'Her sixty-eighth day aboard', text:
`Dov,

Your letter came this morning. I have been on this ship for sixty-eight days.

For sixty-eight days I thought you’d changed your mind. I told people at dinner you’d been taken ill. By the fifth week they were asking how you were and I had to decide what you’d died of. I want you to know that before I explain the arithmetic. The arithmetic isn’t your fault.

“Near enough” is the trouble. Your ship and mine agree about the speed of light to five decimal places. Then they stop agreeing. Anything you post has to catch me up, and I’m running away from it almost as fast as it can run. That’s where your half an hour went.

Here’s the rule. I’ve checked it twice. Whatever my clock says when I write to you, yours will say three times that when you read it. The other way it’s three times and then another sixty-seven days, for the half hour. So you’ll have been gone nearly seven months when you get this. If you answer the same day, I’ll have been gone nearly two years. It goes up in threes after that. I make it eight letters between us before we dock, if we each wait for an answer.

Then I did the last one. It’s twenty-five years to Farrow on the Mill Road. On the Quarry Road it’s seventy-four. It’s printed on the ticket. Did you read the ticket? I’ll be fifty-six when I get off, and you’ll be a hundred and eight.

What was the reason?

Ines

Did Mrs Ashby take the lemon tree? I keep thinking about it on that sill with nobody turning it.` },

  dov2: { by: 'Dov', to: 'Ines', at: 0.56, when: 'Nearly seven months out', text:
`Ines,

I’ve read the ticket. I’d been using it as a bookmark. It does say seventy-four years, in small type, next to the part about luggage.

I’m sorry about the sixty-eight days. I keep going back to that page. I was sat here being pleased with the window and you were deciding what I’d died of. What was it? I’d like it to have been quick.

I went to see the purser. There are berths where you can sleep the whole way, and she had one free. I’d have got off at Farrow at thirty-four with you at fifty-six, and you could have bossed me about. I’d filled in the form. But there’s someone here who needs me every day and wouldn’t last a fortnight if I went under. So I gave the form back.

I can’t say more than that. I know how it sounds. It’s to do with why I was late.

Eight letters isn’t enough for anybody, so I’m not going to wait for answers. I’ll write on Sundays. You’ll get one every three weeks, by your own rule. You needn’t reply to them, I know what you’re like.

They’ve found me work. Half the ceilings in the family quarter are coming down and nobody aboard can plaster. And you can get Farrow on the set in the lounge, only it comes in fast. It gets through about three years there every day, by our clocks, and nobody’s moved in yet. There was a wood on the headland at breakfast. By supper it had burnt, and in the morning it was green again.

The tree’s all right. Don’t worry about the tree.

Dov` },

  ines2: { by: 'Ines', to: 'Dov', at: 1.86, when: 'Twenty-two months out', text:
`Dov,

I’ve had your letter since breakfast and I’ve written this four times. This is the short one.

I want you to go and live there. Whoever it is that needs you every day, I’m glad they’ve got you. You were never late for anything small. Don’t keep a place laid for me. I won’t be keeping one. There’s a man here called Tobias who’s asked me to walk round the garden deck with him, and I’ve said yes.

I’m supposed to be surveying Farrow harbour when we dock. I’ve got it on the set too, nine years a day from where I am, and I’ve drawn the coastline eleven times. Last month there was a whole new island. I’ve stopped drawing it. I’ll do the survey when it holds still.

It was your heart. It was very quick. I gave a short speech.

I’m not going to answer the Sundays. I will read them.

Ines

How do you know the tree’s all right?` },

  dov3: { by: 'Dov', to: 'Ines', at: 5.59, when: 'Five and a half years out', text:
`Ines,

You told me to go and live, so here’s how that’s going. I’ve done four hundred and six ceilings. I’ve started on my own, for practice. I run a choir. I can’t sing. I count them in. There’s a woman called Ruth who looks after the boilers and won’t eat my pastry. I expect you can see where that’s heading. I wanted to tell you myself before one of the Sundays let it slip.

The someone I told you about isn’t Ruth. It isn’t a person at all. I let you think so, and I’ve felt rotten about it since, what is it, five years. I’m still not saying what it is. If you’re cross I won’t find out until I’m eighty-four, and I couldn’t stand the wait.

How do I know about the tree? I’ve just got a feeling.

The light from the window never moves, because we never turn. It comes in at the same place day and night and it’s started to fade the floor. There’s a pale ring on the boards the size of the window. I’ve been moving my chair round it like a cat.

How was Tobias? By the time you read this you’ll have been walking round that garden for fifteen years, so either it went well or you’re very fit.

Dov` },

  ines3: { by: 'Ines', to: 'Dov', at: 16.95, when: 'Nearly seventeen years out', text:
`Dov,

Tobias lasted two years. He’s married to the dentist now and they have me round for dinner. After him there was somebody for longer. That was good, and then it was over, and I’m all right.

I was cross for about a day. Then I got the Sundays out. I’ve kept them in order, two hundred and sixty so far, and I read the lot in one go. You mention toothbrushes a good deal more than most plasterers would.

I used to work out what time it was with you. I did it every night for years, how old you’d be, whether you’d had supper. Then I found out there isn’t an answer. I’d thought I was getting the sum wrong. I took it to a man on C deck who teaches this, and he was very kind, and he said there’s no such thing as what you’re doing now. My now and yours don’t meet up anywhere. I didn’t enjoy that. So I’ve picked one. When I open one of yours, that’s now. He says it isn’t correct.

I’m forty-eight. You’ll be eighty-four when you read this, and I can only picture you with plaster in your hair.

Say hello to Ruth.

Ines

If a thing goes yellow it usually wants iron. An old nail in the water will do it.` },

  dov4: { by: 'Dov', to: 'Ines', at: 51.15, when: 'Fifty-one years out', text:
`Ines,

You were right about the iron. It would have been handy forty-five years ago. How did you know about the iron? I read it out to Ruth and she laughed until she had to sit down, and she wouldn’t tell me why.

That was in March. She died in June. We had forty-three years. She knew all about you. On Sundays she’d say, go on, go and write to your other one. She said you were the only person who’d ever got any sense out of me, and you’d done it in three letters. I’m telling you because everybody here is being sorry at me, and I thought you’d just say something.

I’ve thought about that half hour a lot. If I’d run, I’d have been on your ship, and I’d never have met Ruth or done one ceiling. I wouldn’t give any of that back. I still wish I’d run.

There’s a lad in the choir who’s good at sums, and he went quiet last week, and then he showed me. When you get to Farrow you’ll stop. Everything I’ve posted that hasn’t caught you yet will come in on top of you. Sixty-six years of Sundays in about three weeks. I’m sorry. If I’d known I’d have written less about rice.

I’ve shrunk a bit. I expect you’ll know me anyway. I’ll be the one holding

Never mind.

Dov` },

  ines4: { by: 'Ines', to: 'Dov', at: 24.78, when: 'Posted from the platform', text:
`Dov,

I’m here. It’s cold and there’s a bench. The stationmaster says the Quarry Road is due in twenty-two days, and do you need a hand with anything. I said yes, one tree.

You told me it was all right, you great lump. You were on a ship. There was only one way you could have known.

This will reach you half an hour before you dock. I worked it out. Half an hour, Dov.

Don’t rush. Mind the step. I’ve got us a table.

Ines` },
};



## What to send back

One JSON object and nothing else: {"dov1": "...", "ines1": "...", "dov2": "...", "ines2": "...", "dov3": "...", "ines3": "...", "dov4": "...", "ines4": "..."}. Each is the whole letter, from "Ines," or "Dov," to the signature and any postscript, with a blank line between paragraphs. Use curly apostrophes and quotation marks.
