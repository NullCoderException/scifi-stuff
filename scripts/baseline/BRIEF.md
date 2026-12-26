# The Last Baseline: go over the words

The last chapter of a 3D storybook, told only through museum labels, notices, and the pencil notes people have written on them.

The person this is for loved the pictures, the sound and the ideas, and said the words sounded "decently but not perfectly translated from another language", and "almost eloquent but slightly over the line into 'huh'". They want a native English speaker, and they want each speaker to be a particular person. You wrote another chapter for them in natural, talky English and they approved it.

How to write it:

- Before each line, imagine this person really saying or writing it, then put that down. Use contractions and the joined-up, slightly untidy sentences people use.
- If a fact matters, say it straight. No riddles, no sayings, no clever remark stuck on the end.
- Don't make the reader work out what "it" or "that" or "one" refers to.
- Don't fall into a habit. Vary how things begin and end. Go easy on "honestly", "mind you", "anyway" and question tags.
- Be funny through what people do. Plenty of lines need no joke.
- No dashes as punctuation and no "...".
- Test each line twice: would a real person say this, and could only this one have said it?

- The reader is American. Avoid British words that would stop an American, but "Mr Lisle" can stay.

## The people

**The museum** (board, label and most looks): staff and visitors who are godlike in every way and completely smitten with one ordinary old woman. Think of zoo keepers with a favourite animal who can also talk back. Over-attentive, scrupulously honest, trying to be professional and failing. It never says it adores her. It gives itself away.

**Peg** (P): 61 at the start, 74 at the end. She was once a thunderstorm and chose to become a person. Blunt, unfussy, amused by all the fuss, kinder than she lets on. Writes short.

**Tom** (T): the one before her, dead now. A careful, helpful man who left her notes about everything, and signs them.

**The new one** (S): used to be sixty birds, nine years old when we meet them. Eager, literal, everything is astonishing. By the end, a steady young person of 22.

**A and B**: much older Baselines, a word or two each.

## The job

This draft is already clear, so this is a polish. Many labels are strings of short, even sentences that all sound alike, like a children's primer. Give each speaker their own way of talking. Keep whatever is already funny or touching as it is. Keep every fact and number. A label can be at most 45 words, a board or pencil note at most 25.

The chapter must still make plain, to somebody who hasn't read the others: "the Last Baseline" is a job that people give up being something vast to do; the real job is filling a lamp every nine days in a neighbour's house; and at the end the neighbour, away for a hundred thousand years, has come home. In "house", the "strike" words must appear exactly in that label's text.

Notes from the people building it:

# The Last Baseline: notes for the script writer

Every word in the chapter is in `../src/story.json`. Nothing is recorded or drawn into a picture, so all of it can change. Keep the keys and the `id`s. Pencil notes can be added or removed.

## What happens

You look at a hill that has been sliced open like a doll's house, with a huge museum inside. The camera moves from room to room, one hour later each time, and several years later each time too. So the story covers one day and also thirteen years.

1. **Kitchen.** Peg, 61, waits for toast. You put the bread in, everything goes quiet, and it pops at a random moment. The camera pulls back and you find her little kitchen is on a stage in a hall the size of a cathedral, in front of hundreds of cheering visitors. One is thirty metres tall. One is a nine-year-old child who is sixty white birds.
2. **Lost property.** The museum keeps everything she ever dropped.
3. **Garden.** She answers questions. The last is from the birds.
4. **Gallery.** She straightens one portrait. Then we pull back to thousands. "The Last Baseline" is a job. The first was a real unmodified human; everyone after was a visitor who gave up being something vast in order to take her place.
5. **Changing room.** The birds apply for the job.
6. **Bedroom.** Peg asleep, giants sitting quietly on the steps. The child is nearly a person and has the second bed.
7. **Stairs.** The real job is to fill a lamp in a house on the hill every nine days. Peg's knee gives out and she sends the new one up alone.
8. **House.** This is the house from chapter one, One Slow Thought, whose owner has been away for a hundred thousand years wondering if they left the light on. The new Baseline walks up through the snow. A shadow crosses the window: the owner has come home. So the new Baseline turns round and goes back down. In chapter one you can see those footprints: "One person, this morning. Up to the door and back."

The reader crosses out "who is away" on the label. Then the whole hill in the morning, both of them at breakfast, and the end of the book.

## How the words appear

- **board**: a notice at the top of the screen. The museum's daily news about the Baseline. One or two sentences.
- **label**: a museum label at the bottom left. The museum's voice: it is very clever, it is always right about facts, and it adores her. About 45 words at most.
- **pencil**: handwriting on the label. T is Tom, the Baseline before Peg, long dead. P is Peg. S is the new one, who was sixty birds. A and B are much older Baselines. The reader should be able to follow who is writing. One or two short sentences each.
- **looks**: things in the room you can click, each with a small label.
- **action**: a button.

`{years}` and `{before}` in the gallery are filled in for each portrait from the lists at the end.

Facts to keep: 9 days, 4 million fillings, 100,000 years, 3,118 Baselines, 230 stairs with a bench after 140, and Peg's ages. The lemon tree is from chapter three, the pear tree from chapter two.


## The words now

```json
{
 "title": "The Last Baseline",
 "intro": "The last human being nobody has improved lives in a museum. The visitors are very fond of her.",
 "start": "Open the museum",
 "stops": [
  {
   "key": "kitchen",
   "time": "Ten to nine in the morning",
   "board": "The Baseline is 61. She slept for six hours and ten minutes, and she is making her breakfast.",
   "label": {
    "title": "Kitchen",
    "text": "The Baseline makes toast here every morning. Any of our visitors could work out exactly when the toast will pop up. They have all agreed not to, because it is more fun to wait."
   },
   "pencil": [
    {
     "by": "T",
     "text": "The left side of the toaster is broken. Use the right. Tom"
    },
    {
     "by": "P",
     "text": "Now the right side is broken and the left side works. Peg"
    }
   ],
   "action": "Put the bread in",
   "after": {
    "by": "P",
    "text": "They cheer like that every single day."
   },
   "looks": [
    {
     "id": "kettle",
     "title": "Kettle",
     "text": "The Baseline boils her water before she drinks it. The water is already clean. She says that isn't the point.",
     "pencil": [
      {
       "by": "T",
       "text": "Careful, the handle gets hot."
      },
      {
       "by": "P",
       "text": "It does. I have burned my hand on it four times."
      }
     ]
    },
    {
     "id": "wall",
     "title": "The missing wall",
     "text": "We left one wall off the kitchen so that everybody can see in. We asked the Baseline first, and he said yes.",
     "pencil": [
      {
       "by": "P",
       "text": "That was Tom. Nobody asked me."
      }
     ]
    },
    {
     "id": "lisle",
     "title": "Mr Lisle",
     "text": "The visitor sitting on the left is Mr Lisle. He is thirty metres tall. It took him a year to walk here, and he comes to breakfast every day.",
     "after": true
    },
    {
     "id": "flock",
     "title": "A school visit",
     "text": "This is one pupil, aged nine, who lives in sixty birds at once. We have asked the birds not to land on anything.",
     "pencil": [
      {
       "by": "P",
       "text": "One of them landed on my head. I didn't mind."
      }
     ],
     "after": true
    }
   ]
  },
  {
   "key": "lost",
   "time": "Twenty past ten",
   "board": "The Baseline is 63. She has lost a glove and is looking for it.",
   "label": {
    "title": "Lost property",
    "text": "We keep everything the Baseline has ever lost. So far that is 2,114 pencils, 611 gloves and one tooth. We always know where her things are, but she likes to look for them herself, so we try not to give it away."
   },
   "pencil": [
    {
     "by": "T",
     "text": "Keep your pencil in your hat, then you can't lose it. Tom"
    },
    {
     "by": "P",
     "text": "I lost the hat."
    }
   ],
   "looks": [
    {
     "id": "glove",
     "title": "Yellow glove",
     "text": "She dropped this on the stairs last winter. It is the one she is looking for now. She has walked past it twice, and it is very hard not to say anything."
    },
    {
     "id": "tooth",
     "title": "Tooth",
     "text": "This came out when she was 58. She was very brave about it. We were not."
    },
    {
     "id": "specs",
     "title": "Glasses",
     "text": "This case is for her glasses. It is empty because she is wearing them. She was looking for them all morning."
    }
   ]
  },
  {
   "key": "garden",
   "time": "Eleven o'clock",
   "board": "The Baseline is 64. She is in the garden, answering questions until lunch.",
   "label": {
    "title": "Garden",
    "text": "Every visitor may ask the Baseline one question. Please wait your turn. She can only talk to one person at a time."
   },
   "pencil": [
    {
     "by": "P",
     "text": "They write the questions down, so I write the answers down."
    }
   ],
   "action": "Read a question",
   "questions": [
    {
     "q": "What does it feel like to forget something?",
     "a": "It doesn't feel like anything. Somebody else has to tell you."
    },
    {
     "q": "You only have one heart. Doesn't that worry you?",
     "a": "Only when I'm on the stairs."
    },
    {
     "q": "Are you going to die?",
     "a": "Yes. It says so in the leaflet."
    },
    {
     "q": "We could stop that happening. Would you like us to?",
     "a": "No, thank you. But it's kind of you to keep asking."
    },
    {
     "q": "What is the best thing about being you?",
     "a": "The first cup of tea in the morning."
    },
    {
     "q": "I live in sixty birds. How do you manage with only one body?",
     "a": "You get used to it. Come back on Tuesday and I'll show you how to make toast.",
     "flock": true
    }
   ],
   "looks": [
    {
     "id": "lemon",
     "title": "Lemon tree",
     "text": "This was grown from a cutting. The first tree was carried on a ship for seventy-four years, by a man who was bringing it to a friend.",
     "pencil": [
      {
       "by": "T",
       "text": "If the leaves go yellow, put an old nail in the watering can."
      }
     ]
    },
    {
     "id": "pear",
     "title": "Pear tree",
     "text": "This came from the orchard of a very big ship. The ship grew these pears itself and was proud of them. The ship is gone now.",
     "pencil": [
      {
       "by": "P",
       "text": "They're very good pears."
      }
     ]
    },
    {
     "id": "bench",
     "title": "Bench",
     "text": "This is from the railway station at Farrow. It isn't the first bench they had there. When one wore out, the stationmaster built another, and it was still the station bench."
    }
   ]
  },
  {
   "key": "gallery",
   "time": "Two in the afternoon",
   "board": "The Baseline is 66. She has a cold, and we are all very worried about it.",
   "label": {
    "title": "Tom Bell, the Last Baseline",
    "text": "Tom lived here for thirty-four years. Peg took over from him."
   },
   "pencil": [
    {
     "by": "P",
     "text": "I've hung him a bit crooked. He would hate that."
    }
   ],
   "action": "Step back",
   "reveal": {
    "title": "Gallery",
    "text": "There have been 3,118 Last Baselines. The first one really was the last person born with nothing changed. When she died, one of our visitors missed her so much that they asked to be turned into an ordinary person and take her place. Somebody has done the same ever since."
   },
   "revealPencil": [
    {
     "by": "A",
     "text": "I was a choir before this."
    },
    {
     "by": "B",
     "text": "I was a bridge, and then a judge."
    },
    {
     "by": "T",
     "text": "I came here on a school trip. Tom"
    },
    {
     "by": "P",
     "text": "I was a thunderstorm. Peg"
    }
   ],
   "looks": [
    {
     "id": "ada",
     "title": "Ada Crewe, the first",
     "text": "Ada never wanted to be changed. She lived in this hill, and she looked after a lamp for a neighbour who had gone away.",
     "after": true
    },
    {
     "id": "hook",
     "title": "An empty hook",
     "text": "This one is for Peg. We don't like to talk about it.",
     "pencil": [
      {
       "by": "P",
       "text": "Hang me straight, please."
      }
     ],
     "after": true
    }
   ],
   "portrait": "Lived here for {years} years. Before that, {before}."
  },
  {
   "key": "change",
   "time": "Half past four",
   "board": "The Baseline is 70. She is in a meeting and has asked us not to listen.",
   "label": {
    "title": "Changing room",
    "text": "This is where a visitor is turned into an ordinary person. It takes about a year. We keep everything we take out, in case they want it back. They can stop at any time, and most of them do."
   },
   "pencil": [],
   "form": [
    {
     "by": "P",
     "text": "Why do you want to do this?"
    },
    {
     "by": "S",
     "text": "When the toast popped up, you jumped. You've made toast every day of your life and you still jumped. I always know what's going to happen. I'd like to find out what that's like."
    },
    {
     "by": "P",
     "text": "You'll get old. One of your knees will go."
    },
    {
     "by": "S",
     "text": "Which one?"
    },
    {
     "by": "P",
     "text": "Nobody can tell you that."
    },
    {
     "by": "S",
     "text": "Good."
    }
   ],
   "looks": [
    {
     "id": "wings",
     "title": "Drawers on the left",
     "text": "Wings go in here. So does the ability to always know which way is north. People say that's the one they miss."
    },
    {
     "id": "storm",
     "title": "Peg's drawer",
     "text": "This holds one thunderstorm. It has been in here for forty years and it is still going.",
     "pencil": [
      {
       "by": "P",
       "text": "If you put your ear against the wood you can hear me."
      }
     ]
    }
   ]
  },
  {
   "key": "bed",
   "time": "Ten at night",
   "board": "The Baseline is 72. She is asleep. Please be quiet.",
   "label": {
    "title": "Bedroom",
    "text": "The museum closes at night so that the Baseline can sleep. Some of the visitors don't like to leave her. They sit on the steps, as quietly as they can, until she wakes up."
   },
   "pencil": [
    {
     "by": "T",
     "text": "If you hear a noise at three in the morning, it's only the water pipe. Tom"
    },
    {
     "by": "P",
     "text": "It isn't the pipe. It's all of them telling each other to be quiet."
    }
   ],
   "looks": [
    {
     "id": "second",
     "title": "Second bed",
     "text": "We put this in last spring for the new trainee. The trainee used to be sixty birds.",
     "pencil": [
      {
       "by": "S",
       "text": "I had a dream last night! Why did nobody tell me about dreams?"
      },
      {
       "by": "P",
       "text": "Sorry. I forgot you didn't know."
      }
     ]
    },
    {
     "id": "picture",
     "title": "Picture of a house",
     "text": "This is the house at the top of the hill. It isn't part of the museum.",
     "pencil": [
      {
       "by": "P",
       "text": "But it's the reason we're all here."
      }
     ]
    }
   ]
  },
  {
   "key": "stairs",
   "time": "Twenty to seven the next morning",
   "board": "The Baseline is 74. Her left knee hurts. There are 230 stairs.",
   "label": {
    "title": "Stairs",
    "text": "These stairs go up to a house with a lamp in the window. The lamp has to be filled with oil every nine days. The first Baseline promised a neighbour she would do it, and every Baseline since has kept her promise. The museum was only built to keep them warm."
   },
   "pencil": [
    {
     "by": "T",
     "text": "There's a bench after 140 steps. Sit down on it. Tom"
    },
    {
     "by": "P",
     "text": "I can't do the rest today. You take the oil up. I'll wait here for you."
    },
    {
     "by": "S",
     "text": "By myself?"
    },
    {
     "by": "P",
     "text": "You'll be fine. Come back and tell me how it went."
    }
   ],
   "looks": [
    {
     "id": "tally",
     "title": "Chalk marks",
     "text": "There is one mark for each time the lamp has been filled. There are more than four million."
    }
   ]
  },
  {
   "key": "house",
   "time": "Seven o'clock",
   "board": "The Baseline is 22. This is the first time they have been up here alone.",
   "label": {
    "title": "Lamp",
    "text": "This is not part of our collection. It belongs to a neighbour, who is away."
   },
   "note": "Please could you keep the lamp going while I'm out? The oil is under the stairs. I won't be long.",
   "noteTitle": "A note, pinned beside the door. It is a hundred thousand years old.",
   "pencil": [
    {
     "by": "S",
     "text": "I went up to fill the lamp, but there was somebody in the house. I think the neighbour is home."
    }
   ],
   "strike": {
    "words": "who is away",
    "action": "Cross it out"
   },
   "last": "There were two Baselines at breakfast this morning. They both jumped when the toast popped up.",
   "end": "The end"
  }
 ]
}
```

## What to send back

The same JSON object, complete, with the same keys, ids, order and structure, and nothing else. Change only words that are read on screen.
