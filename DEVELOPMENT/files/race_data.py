#!/usr/bin/env python3
"""
Race-specific data for all 18 Anbennar races, translated from EU4 source material
(race wiki bonuses + racial_pop_modifiers.txt) into SoS stat conventions.

TRANSLATION PHILOSOPHY (my instincts, for you to validate/override):
---------------------------------------------------------------------
EU4 modifiers are NATION-scope and abstract; SoS BOOSTs are PER-CITIZEN and physical.
I mapped them along these axes:

1. LIFESPAN: EU4 flavor about long/short life -> PHYSICS_DEATH_AGE>MUL.
   Humans = 1.0 baseline. Elves "live for centuries" -> 3.0. Dwarves long-lived -> 2.5.
   Orcs/Goblins "breed fast, die young" -> 0.6-0.8. Half-races near human.

2. PRODUCTION FLAVOR: EU4 local_production_efficiency / trade_goods bonuses -> ROOM_*>MUL
   on the relevant building family.
   - Dwarves (forts, build cost, "intricate works") -> ROOM_MINE/REFINER/WORKSHOP up, FARM down
   - Gnomes ("clever tinkers, institutions, academia") -> LABORATORY/LIBRARY/UNIVERSITY up
   - Elves ("elvish crafts", production when integrated) -> WORKSHOP/ORCHARD up, MINE down
   - Halflings ("development cost, urban odd jobs, trade") -> FARM/ORCHARD up, civic trade up
   - Mechanim ("production efficiency, build time, no needs") -> WORKSHOP/REFINER up, needs off
   - Lizardfolk ("workhorses, defense, weapons") -> WORKSHOP up, BATTLE up
   - Hobgoblins ("taskmasters, manpower, reduce unrest") -> military rooms up, BEHAVIOUR_LAWFULNESS up

3. COMBAT: EU4 discipline/morale/manpower -> BATTLE_*. Martial races get +MORALE,
   +damage. Bookish races (Gnomes, Elves) get small combat or neutral.

4. BREEDING/POP: EU4 growth flavor -> POP_GROWTH + PHYSICS_REPRODUCTION_SPEED.
   Goblins/Orcs breed fast (high growth). Elves/Dwarves slow. Mechanim assembled (0 natural).

5. CLIMATE/TERRAIN: thematic homelands. Dwarves/Orcs mountains, Elves forests,
   Lizardfolk wet/hot, Kobolds caves(mountain), Harpies mountains, Trolls cold.

6. RELIGION: each race gets the standard idiom RELIGION*>ADD: -0.9 plus their
   patron faith boosted. I've left a generic placeholder you'll likely retheme to
   Anbennar's actual pantheon (Regent Court, Jaddari, Ravelian, etc.).

These are STARTING POINTS sized to sit in the same numeric ranges as the 7 vanilla
races, deliberately not min-maxed. Validate and iterate.
"""

# Size notes: HEIGHT/WIDTH in vanilla range from 4-7 (humanoid) to 12-13 (giant Cantor/Argonosh).
# Humanoid races kept near human (6x9). Big races (Ogres, Trolls) larger. Small races
# (Halflings, Gnomes, Kobolds, Goblins) smaller.

RACE_DATA = {
    "Humans": {
        # The baseline. Kept essentially vanilla-human with light cleanup.
        "PLAYABLE": "true",
        "HEIGHT": "6", "WIDTH": "9", "BABY_DAYS": "12", "CHILD_DAYS": "80",
        "SLAVE_PRICE": "11", "SLAVE_PRICE_RECOVERY": "0.5", "RAID_MERCINARY": "1.0",
        "BIO_FILE_SPECIFIC": "Human",
        "POP_MAX": "1.0", "POP_GROWTH": "0.075",
        "CLIMATE": "COLD: 0.8,\nTEMPERATE: 1.0,\nHOT: 0.8,",
        "TERRAIN": "MOUNTAIN: 0.2,\nFOREST: 0.2,\nNONE: 1.5,",
        "RESOURCE": "MEAT: 30,\nLEATHER: 10,",
        "BOOST": (
            "RELIGION*>ADD: -0.9,\n"
            "PHYSICS_RESISTANCE_COLD>ADD: -0.15,\n"
            "PHYSICS_RESISTANCE_HOT>ADD: -0.15,\n"
            "PHYSICS_DEATH_AGE>MUL: 1.0,\n"
            "BATTLE_BLUNT_ATTACK>ADD: 10,\n"
            "CIVIC_IMMIGRATION>MUL: 1.5,\n"
            "BEHAVIOUR_LAWFULNESS>MUL: 0.75,\n"
            "ROOM_UNIVERSITY*>MUL: 1.5,\n"
            "ROOM_SCHOOL*>MUL: 1.5,\n"
            "ROOM_FARM*>MUL: 1.1,\n"
            "ROOM_ORCHARD*>MUL: 1.1,\n"
            "ROOM_LIBRARY*>MUL: 1.25,\n"
            "ROOM_ADMIN*>MUL: 1.25,\n"
            "ROOM_LABORATORY*>MUL: 1.25,"
        ),
        "_design": "Generalist. Immigration + education + adaptable farming. No strong penalties. The yardstick.",
    },

    "Elves": {
        # EU4: long-lived (300yr), elvish crafts boost economy when integrated, tax/trade/production.
        "PLAYABLE": "true",
        "HEIGHT": "6", "WIDTH": "8", "BABY_DAYS": "16", "CHILD_DAYS": "120",
        "SLAVE_PRICE": "14", "SLAVE_PRICE_RECOVERY": "0.4", "RAID_MERCINARY": "0.5",
        "BIO_FILE_SPECIFIC": "",
        "POP_MAX": "0.8", "POP_GROWTH": "0.03",  # slow breeders, long-lived
        "CLIMATE": "COLD: 0.7,\nTEMPERATE: 1.0,\nHOT: 0.7,",
        "TERRAIN": "MOUNTAIN: 0.1,\nFOREST: 1.5,\nNONE: 0.8,",  # forest-dwellers
        "RESOURCE": "MEAT: 25,\nLEATHER: 10,",
        "BOOST": (
            "RELIGION*>ADD: -0.9,\n"
            "PHYSICS_RESISTANCE_COLD>ADD: -0.1,\n"
            "PHYSICS_RESISTANCE_HOT>ADD: -0.1,\n"
            "PHYSICS_DEATH_AGE>MUL: 3.0,\n"          # centuries-long lifespan
            "PHYSICS_MASS>MUL: 0.9,\n"
            "PHYSICS_REPRODUCTION_SPEED>MUL: 0.5,\n"  # slow to reproduce
            "BATTLE_RANGED_BOW>MUL: 1.5,\n"          # classic elven archery
            "BATTLE_DEXTERITY>MUL: 1.25,\n"
            "BATTLE_MORALE>MUL: 1.1,\n"
            "BEHAVIOUR_SANITY>MUL: 1.5,\n"
            "ROOM_WORKSHOP*>MUL: 1.3,\n"             # elvish crafts
            "ROOM_WORKSHOP_JEWELRY>MUL: 1.5,\n"
            "ROOM_ORCHARD*>MUL: 1.4,\n"
            "ROOM_FARM*>MUL: 1.1,\n"
            "ROOM_MINE*>MUL: 0.7,\n"                 # dislike delving
            "ROOM_UNIVERSITY*>MUL: 1.25,\n"
            "ROOM_LIBRARY*>MUL: 1.25,\n"
            "CIVIC_IMMIGRATION>MUL: 0.6,"            # insular
        ),
        "_design": "Long-lived artisan-archers. Slow pop but high-value craft output + orchards. Weak miners, insular immigration.",
    },

    "Dwarves": {
        # EU4: -fort maint, -build cost, trade_goods_size (intricate works), sturdy, long-lived.
        "PLAYABLE": "true",
        "HEIGHT": "4", "WIDTH": "8", "BABY_DAYS": "16", "CHILD_DAYS": "100",
        "SLAVE_PRICE": "12", "SLAVE_PRICE_RECOVERY": "0.4", "RAID_MERCINARY": "0.75",
        "BIO_FILE_SPECIFIC": "",
        "POP_MAX": "0.85", "POP_GROWTH": "0.035",
        "CLIMATE": "COLD: 1.0,\nTEMPERATE: 0.9,\nHOT: 0.6,",
        "TERRAIN": "MOUNTAIN: 5.0,\nFOREST: 0.1,\nNONE: 0.2,",  # mountain halls
        "RESOURCE": "MEAT: 25,\nLEATHER: 5,\nORE: 10,",
        "BOOST": (
            "RELIGION*>ADD: -0.9,\n"
            "PHYSICS_RESISTANCE_COLD>ADD: 0.3,\n"
            "PHYSICS_RESISTANCE_HOT>ADD: -0.2,\n"
            "PHYSICS_DEATH_AGE>MUL: 2.5,\n"          # long-lived
            "PHYSICS_MASS>MUL: 1.1,\n"
            "PHYSICS_SPEED>MUL: 0.85,\n"             # short legs
            "BATTLE_BLUNT_ATTACK>ADD: 15,\n"
            "BATTLE_BLOCK>MUL: 1.25,\n"
            "BATTLE_MORALE>MUL: 1.1,\n"
            "BEHAVIOUR_LAWFULNESS>MUL: 1.0,\n"
            "WORLD_BUILDING_MINE*>MUL: 1.5,\n"
            "ROOM_MINE*>MUL: 1.5,\n"                 # master miners
            "ROOM_REFINER*>MUL: 1.3,\n"             # smelting/smithing
            "ROOM_WORKSHOP*>MUL: 1.25,\n"
            "ROOM_WORKSHOP_SMITHY>MUL: 1.5,\n"
            "ROOM_WORKSHOP_JEWELRY>MUL: 1.4,\n"     # intricate works
            "ROOM_WORKSHOP_MASON>MUL: 1.4,\n"
            "ROOM_FARM*>MUL: 0.6,\n"                 # poor farmers underground
            "ROOM_ORCHARD*>MUL: 0.5,\n"
            "ROOM_STOCKPILE>ADD: 6,\n"
            "CIVIC_MAINTENANCE>ADD: 0.2,"            # -build/fort cost analog
        ),
        "_design": "Mountain master-miners/smiths. Sturdy, cold-resistant, lawful, long-lived. Excellent industry, poor agriculture.",
    },

    "Gnomes": {
        # EU4: production efficiency + institution spread + academia ("booming academic community").
        "PLAYABLE": "true",
        "HEIGHT": "4", "WIDTH": "6", "BABY_DAYS": "14", "CHILD_DAYS": "90",
        "SLAVE_PRICE": "11", "SLAVE_PRICE_RECOVERY": "0.4", "RAID_MERCINARY": "0.4",
        "BIO_FILE_SPECIFIC": "",
        "POP_MAX": "0.7", "POP_GROWTH": "0.04",
        "CLIMATE": "COLD: 0.8,\nTEMPERATE: 1.0,\nHOT: 0.8,",
        "TERRAIN": "MOUNTAIN: 0.8,\nFOREST: 0.5,\nNONE: 1.0,",
        "RESOURCE": "MEAT: 20,\nLEATHER: 10,",
        "BOOST": (
            "RELIGION*>ADD: -0.9,\n"
            "PHYSICS_RESISTANCE_COLD>ADD: -0.1,\n"
            "PHYSICS_RESISTANCE_HOT>ADD: -0.1,\n"
            "PHYSICS_DEATH_AGE>MUL: 1.6,\n"
            "PHYSICS_MASS>MUL: 0.6,\n"
            "PHYSICS_SPEED>MUL: 0.9,\n"
            "BATTLE_BLUNT_ATTACK>ADD: 5,\n"
            "BATTLE_MORALE>MUL: 0.85,\n"             # not warriors
            "CIVIC_INNOVATION>MUL: 2.0,\n"           # clever tinkers
            "CIVIC_KNOWLEDGE>MUL: 2.0,\n"
            "ROOM_LABORATORY*>MUL: 2.0,\n"           # academic community
            "ROOM_LIBRARY*>MUL: 1.75,\n"
            "ROOM_UNIVERSITY*>MUL: 1.75,\n"
            "ROOM_SCHOOL*>MUL: 1.5,\n"
            "ROOM_WORKSHOP_MECHANIC>MUL: 1.5,\n"     # tinkers
            "ROOM_REFINER*>MUL: 1.2,\n"
            "ROOM_FARM*>MUL: 0.8,"
        ),
        "_design": "Tiny tinker-academics. The science/innovation race: laboratories, libraries, mechanic workshops. Physically frail.",
    },

    "Halflings": {
        # EU4: -development cost, +province trade power, urban odd jobs, growing provinces.
        "PLAYABLE": "true",
        "HEIGHT": "4", "WIDTH": "6", "BABY_DAYS": "10", "CHILD_DAYS": "70",
        "SLAVE_PRICE": "9", "SLAVE_PRICE_RECOVERY": "0.5", "RAID_MERCINARY": "0.3",
        "BIO_FILE_SPECIFIC": "",
        "POP_MAX": "1.0", "POP_GROWTH": "0.09",   # abundant, versatile
        "CLIMATE": "COLD: 0.7,\nTEMPERATE: 1.0,\nHOT: 0.8,",
        "TERRAIN": "MOUNTAIN: 0.2,\nFOREST: 0.5,\nNONE: 1.5,",
        "RESOURCE": "MEAT: 20,\nLEATHER: 10,",
        "BOOST": (
            "RELIGION*>ADD: -0.9,\n"
            "PHYSICS_RESISTANCE_COLD>ADD: -0.1,\n"
            "PHYSICS_RESISTANCE_HOT>ADD: -0.05,\n"
            "PHYSICS_DEATH_AGE>MUL: 1.2,\n"
            "PHYSICS_MASS>MUL: 0.5,\n"
            "PHYSICS_SPEED>MUL: 0.95,\n"
            "BATTLE_RANGED_BOW>MUL: 1.2,\n"          # slings/thrown
            "BATTLE_DEXTERITY>MUL: 1.2,\n"
            "BATTLE_MORALE>MUL: 0.9,\n"
            "BEHAVIOUR_HAPPINESS>MUL: 1.25,\n"       # content folk
            "CIVIC_IMMIGRATION>MUL: 1.75,\n"         # abundant/versatile
            "ROOM_FARM*>MUL: 1.4,\n"                 # love growing things
            "ROOM_ORCHARD*>MUL: 1.5,\n"
            "ROOM_FARM_HERB>MUL: 1.5,\n"
            "ROOM_REFINER_BREWERY>MUL: 1.3,\n"       # food/drink culture
            "ROOM_WORKSHOP*>MUL: 1.0,\n"
            "ROOM_MINE*>MUL: 0.7,"
        ),
        "_design": "Cheerful, abundant agrarians + traders. Fast pop growth, strong farms/orchards, urban versatility. Not miners or warriors.",
    },

    "Orcs": {
        # EU4 (Orc): strong manpower/shock, breed fast, brutal. Pop file shares dwarf territory (mountains).
        "PLAYABLE": "true",
        "HEIGHT": "7", "WIDTH": "10", "BABY_DAYS": "8", "CHILD_DAYS": "50",
        "SLAVE_PRICE": "10", "SLAVE_PRICE_RECOVERY": "0.5", "RAID_MERCINARY": "1.5",
        "BIO_FILE_SPECIFIC": "",
        "POP_MAX": "1.0", "POP_GROWTH": "0.15",   # breed fast
        "CLIMATE": "COLD: 0.7,\nTEMPERATE: 0.9,\nHOT: 1.0,",
        "TERRAIN": "MOUNTAIN: 1.5,\nFOREST: 0.5,\nNONE: 1.0,",
        "RESOURCE": "MEAT: 35,\nLEATHER: 15,",
        "BOOST": (
            "RELIGION*>ADD: -0.9,\n"
            "PHYSICS_RESISTANCE_COLD>ADD: 0.1,\n"
            "PHYSICS_RESISTANCE_HOT>ADD: 0.1,\n"
            "PHYSICS_DEATH_AGE>MUL: 0.7,\n"          # die young
            "PHYSICS_MASS>MUL: 1.3,\n"
            "PHYSICS_SPEED>MUL: 1.1,\n"
            "PHYSICS_HEALTH>MUL: 1.5,\n"             # tough
            "BATTLE_SLASH_ATTACK>ADD: 2.0,\n"
            "BATTLE_BLUNT_ATTACK>ADD: 25,\n"
            "BATTLE_MORALE>MUL: 1.4,\n"              # ferocious
            "BATTLE_OFFENCE_SKILL>MUL: 1.2,\n"
            "BEHAVIOUR_LAWFULNESS>MUL: 0.6,\n"       # unruly
            "BEHAVIOUR_SANITY>MUL: 0.9,\n"
            "ROOM_MINE*>MUL: 1.2,\n"                 # shares dwarf-style delving
            "ROOM_WORKSHOP_SMITHY>MUL: 1.2,\n"       # crude weaponsmithing
            "ROOM_FARM*>MUL: 0.7,\n"
            "ROOM_UNIVERSITY*>MUL: 0.5,\n"
            "ROOM_SCHOOL*>MUL: 0.5,\n"
            "ROOM_HUNTER*>MUL: 1.3,"
        ),
        "_design": "Fast-breeding warrior horde. High growth, brutal melee, tough bodies, short lives. Poor scholars/farmers, decent crude industry.",
    },

    "Goblins": {
        # EU4 (Goblin): cheap expendable, swarm, breed extremely fast, weak individually.
        "PLAYABLE": "true",
        "HEIGHT": "4", "WIDTH": "6", "BABY_DAYS": "6", "CHILD_DAYS": "40",
        "SLAVE_PRICE": "5", "SLAVE_PRICE_RECOVERY": "0.6", "RAID_MERCINARY": "1.0",
        "BIO_FILE_SPECIFIC": "",
        "POP_MAX": "1.0", "POP_GROWTH": "0.2",    # swarming
        "CLIMATE": "COLD: 0.6,\nTEMPERATE: 1.0,\nHOT: 1.0,",
        "TERRAIN": "MOUNTAIN: 1.2,\nFOREST: 1.0,\nNONE: 1.0,",
        "RESOURCE": "MEAT: 15,\nLEATHER: 10,",
        "BOOST": (
            "RELIGION*>ADD: -0.9,\n"
            "PHYSICS_RESISTANCE_COLD>ADD: -0.1,\n"
            "PHYSICS_RESISTANCE_HOT>ADD: 0.1,\n"
            "PHYSICS_DEATH_AGE>MUL: 0.6,\n"          # very short-lived
            "PHYSICS_MASS>MUL: 0.5,\n"
            "PHYSICS_SPEED>MUL: 1.15,\n"
            "PHYSICS_REPRODUCTION_SPEED>MUL: 1.5,\n" # breed like vermin
            "BATTLE_BLUNT_ATTACK>ADD: 3,\n"
            "BATTLE_MORALE>MUL: 0.7,\n"              # cowardly
            "BATTLE_DEXTERITY>MUL: 1.15,\n"
            "BEHAVIOUR_LAWFULNESS>MUL: 0.5,\n"
            "BEHAVIOUR_SUBMISSION>MUL: 1.3,\n"       # easily cowed
            "ROOM_MINE*>MUL: 1.15,\n"               # tunnel-dwellers
            "ROOM_WORKSHOP_MECHANIC>MUL: 1.2,\n"     # crude contraptions
            "ROOM_REFINER*>MUL: 1.1,\n"
            "ROOM_FARM*>MUL: 0.8,\n"
            "CIVIC_IMMIGRATION>MUL: 2.0,"            # swarm in
        ),
        "_design": "Expendable swarming tunnel-folk. Extreme growth, cheap, weak/cowardly individually, crude tinkering. The zerg option.",
    },

    "Hobgoblins": {
        # EU4 (Hobgoblin pop): -unrest, +manpower, taskmasters/protectors, military discipline.
        "PLAYABLE": "true",
        "HEIGHT": "6", "WIDTH": "9", "BABY_DAYS": "8", "CHILD_DAYS": "55",
        "SLAVE_PRICE": "11", "SLAVE_PRICE_RECOVERY": "0.5", "RAID_MERCINARY": "1.25",
        "BIO_FILE_SPECIFIC": "",
        "POP_MAX": "0.9", "POP_GROWTH": "0.08",
        "CLIMATE": "COLD: 0.8,\nTEMPERATE: 1.0,\nHOT: 0.9,",
        "TERRAIN": "MOUNTAIN: 1.0,\nFOREST: 0.5,\nNONE: 1.2,",
        "RESOURCE": "MEAT: 30,\nLEATHER: 15,",
        "BOOST": (
            "RELIGION*>ADD: -0.9,\n"
            "PHYSICS_RESISTANCE_COLD>ADD: 0.0,\n"
            "PHYSICS_RESISTANCE_HOT>ADD: 0.1,\n"
            "PHYSICS_DEATH_AGE>MUL: 0.8,\n"
            "PHYSICS_MASS>MUL: 1.1,\n"
            "BATTLE_SLASH_ATTACK>ADD: 1.5,\n"
            "BATTLE_PIERCE_ATTACK>ADD: 1.0,\n"
            "BATTLE_FORMATION_SKILL>ADD: 1.0,\n"     # disciplined ranks
            "BATTLE_MORALE>MUL: 1.3,\n"
            "BATTLE_DEFENCE_SKILL>MUL: 1.2,\n"
            "BEHAVIOUR_LAWFULNESS>MUL: 1.5,\n"       # martial order / taskmasters
            "BEHAVIOUR_SUBMISSION>MUL: 0.8,\n"
            "ACTIVITY_PUNISHMENT>MUL: 1.25,\n"       # enforcers
            "ROOM_BARRACKS*>MUL: 1.4,\n"
            "ROOM_ADMIN*>MUL: 1.2,\n"               # organizers
            "ROOM_WORKSHOP_SMITHY>MUL: 1.2,\n"
            "ROOM_FARM*>MUL: 0.9,"
        ),
        "_design": "Disciplined martial taskmasters. Best soldiers (formation/morale/defense), lawful enforcers, good admin. The military-order race.",
    },

    "Kobolds": {
        # EU4 (Kobold): cave-dwelling, trap-makers, weak but industrious, dragon-reverent.
        "PLAYABLE": "true",
        "HEIGHT": "4", "WIDTH": "6", "BABY_DAYS": "7", "CHILD_DAYS": "45",
        "SLAVE_PRICE": "6", "SLAVE_PRICE_RECOVERY": "0.6", "RAID_MERCINARY": "0.6",
        "BIO_FILE_SPECIFIC": "",
        "POP_MAX": "1.0", "POP_GROWTH": "0.15",
        "CLIMATE": "COLD: 0.7,\nTEMPERATE: 1.0,\nHOT: 0.9,",
        "TERRAIN": "MOUNTAIN: 2.0,\nFOREST: 0.5,\nNONE: 0.8,",  # caves
        "RESOURCE": "MEAT: 15,\nLEATHER: 10,",
        "BOOST": (
            "RELIGION*>ADD: -0.9,\n"
            "PHYSICS_RESISTANCE_COLD>ADD: 0.1,\n"
            "PHYSICS_RESISTANCE_HOT>ADD: 0.0,\n"
            "PHYSICS_DEATH_AGE>MUL: 0.7,\n"
            "PHYSICS_MASS>MUL: 0.45,\n"
            "PHYSICS_SPEED>MUL: 1.1,\n"
            "PHYSICS_REPRODUCTION_SPEED>MUL: 1.25,\n"
            "BATTLE_BLUNT_ATTACK>ADD: 2,\n"
            "BATTLE_MORALE>MUL: 0.7,\n"
            "BATTLE_DEXTERITY>MUL: 1.2,\n"
            "BEHAVIOUR_SUBMISSION>MUL: 1.4,\n"       # servile (to dragons/strong)
            "BEHAVIOUR_LAWFULNESS>MUL: 1.1,\n"
            "ROOM_MINE*>MUL: 1.4,\n"                 # cave-diggers
            "ROOM_WORKSHOP_MECHANIC>MUL: 1.3,\n"     # trap-makers
            "ROOM_REFINER*>MUL: 1.15,\n"
            "ROOM_STOCKPILE>ADD: 3,\n"
            "ROOM_FARM*>MUL: 0.7,\n"
            "CIVIC_IMMIGRATION>MUL: 1.5,"
        ),
        "_design": "Small servile cave-miners and trap-tinkers. Fast growth, strong mining/mechanic work, submissive, weak in open battle.",
    },

    "Lizardfolk": {
        # EU4 (Lizardfolk pop): workhorses, production efficiency, defense, weapon-equipping, cold-blooded.
        "PLAYABLE": "true",
        "HEIGHT": "7", "WIDTH": "10", "BABY_DAYS": "12", "CHILD_DAYS": "85",
        "SLAVE_PRICE": "10", "SLAVE_PRICE_RECOVERY": "0.45", "RAID_MERCINARY": "1.0",
        "BIO_FILE_SPECIFIC": "",
        "POP_MAX": "0.9", "POP_GROWTH": "0.06",
        "CLIMATE": "COLD: 0.2,\nTEMPERATE: 0.8,\nHOT: 1.5,",   # cold-blooded
        "TERRAIN": "WET: 1.5,\nOCEAN: 1.0,\nFOREST: 0.8,\nNONE: 0.8,",
        "RESOURCE": "MEAT: 35,\nLEATHER: 20,",
        "BOOST": (
            "RELIGION*>ADD: -0.9,\n"
            "PHYSICS_RESISTANCE_COLD>ADD: -0.4,\n"   # cold-blooded weakness
            "PHYSICS_RESISTANCE_HOT>ADD: 0.4,\n"
            "PHYSICS_DEATH_AGE>MUL: 1.1,\n"
            "PHYSICS_MASS>MUL: 1.2,\n"
            "PHYSICS_HEALTH>MUL: 1.3,\n"
            "BATTLE_SLASH_ATTACK>ADD: 1.5,\n"        # claws/teeth
            "BATTLE_SLASH_DEFENCE>ADD: 2.0,\n"       # scaled hide
            "BATTLE_PIERCE_DEFENCE>ADD: 1.0,\n"
            "BATTLE_MORALE>MUL: 1.15,\n"
            "BEHAVIOUR_SANITY>MUL: 1.2,\n"           # stoic
            "ROOM_WORKSHOP*>MUL: 1.25,\n"           # production workhorses
            "ROOM_FISHERY*>MUL: 1.4,\n"             # aquatic
            "ROOM_FARM*>MUL: 1.0,\n"
            "ROOM_MINE*>MUL: 1.0,\n"
            "WORLD_BUILDING_PASTURE_FISHERY*>MUL: 1.4,\n"
            "ROOM_UNIVERSITY*>MUL: 0.6,"
        ),
        "_design": "Cold-blooded scaled workhorses. Hot-climate, strong armor/defense + fishing + general production. Suffer in cold, weak scholars.",
    },

    "Harimari": {
        # EU4 (Harimari): jungle elephant-folk, hostile attrition (defenders), -governing cost, spiritual.
        "PLAYABLE": "true",
        "HEIGHT": "8", "WIDTH": "11", "BABY_DAYS": "16", "CHILD_DAYS": "110",
        "SLAVE_PRICE": "13", "SLAVE_PRICE_RECOVERY": "0.35", "RAID_MERCINARY": "0.75",
        "BIO_FILE_SPECIFIC": "",
        "POP_MAX": "0.75", "POP_GROWTH": "0.04",
        "CLIMATE": "COLD: 0.3,\nTEMPERATE: 0.8,\nHOT: 1.3,",
        "TERRAIN": "FOREST: 1.5,\nWET: 1.0,\nNONE: 0.8,",   # jungle
        "RESOURCE": "MEAT: 30,\nLEATHER: 15,",
        "BOOST": (
            "RELIGION*>ADD: -0.9,\n"
            "PHYSICS_RESISTANCE_COLD>ADD: -0.3,\n"
            "PHYSICS_RESISTANCE_HOT>ADD: 0.3,\n"
            "PHYSICS_DEATH_AGE>MUL: 1.8,\n"          # long-lived/wise
            "PHYSICS_MASS>MUL: 1.6,\n"               # large
            "PHYSICS_SPEED>MUL: 0.95,\n"
            "PHYSICS_HEALTH>MUL: 1.5,\n"
            "BATTLE_BLUNT_ATTACK>ADD: 30,\n"         # tusks/mass
            "BATTLE_BLUNT_DEFENCE>ADD: 10,\n"
            "BATTLE_MORALE>MUL: 1.2,\n"
            "BEHAVIOUR_SANITY>MUL: 1.5,\n"           # spiritual/wise
            "BEHAVIOUR_LAWFULNESS>MUL: 1.2,\n"
            "ROOM_UNIVERSITY*>MUL: 1.3,\n"           # contemplative scholars
            "ROOM_LIBRARY*>MUL: 1.3,\n"
            "ROOM_FARM*>MUL: 1.1,\n"
            "ROOM_ORCHARD*>MUL: 1.2,\n"
            "ROOM_MINE*>MUL: 0.7,"
        ),
        "_design": "Large, wise, long-lived jungle elephant-folk. Tough defenders + contemplative scholars. Hot-climate, slow-growing, heavy hitters.",
    },

    "Harpies": {
        # EU4 (Harpy): raiders, mountain-nesting, mobile, fierce but disorganized.
        "PLAYABLE": "true",
        "HEIGHT": "5", "WIDTH": "8", "BABY_DAYS": "10", "CHILD_DAYS": "65",
        "SLAVE_PRICE": "9", "SLAVE_PRICE_RECOVERY": "0.5", "RAID_MERCINARY": "1.25",
        "BIO_FILE_SPECIFIC": "",
        "POP_MAX": "0.8", "POP_GROWTH": "0.06",
        "CLIMATE": "COLD: 0.8,\nTEMPERATE: 1.0,\nHOT: 0.8,",
        "TERRAIN": "MOUNTAIN: 2.5,\nFOREST: 0.3,\nNONE: 0.6,",  # cliff-nesters
        "RESOURCE": "MEAT: 25,\nLEATHER: 5,\nFEATHER: 10,",
        "BOOST": (
            "RELIGION*>ADD: -0.9,\n"
            "PHYSICS_RESISTANCE_COLD>ADD: 0.1,\n"
            "PHYSICS_RESISTANCE_HOT>ADD: -0.1,\n"
            "PHYSICS_DEATH_AGE>MUL: 1.0,\n"
            "PHYSICS_MASS>MUL: 0.6,\n"               # hollow bones
            "PHYSICS_SPEED>MUL: 1.4,\n"              # flighted
            "PHYSICS_ACCELERATION>MUL: 1.3,\n"
            "BATTLE_RANGED_BOW>MUL: 1.3,\n"
            "BATTLE_DEXTERITY>MUL: 1.4,\n"
            "BATTLE_SLASH_ATTACK>ADD: 1.0,\n"        # talons
            "BATTLE_MORALE>MUL: 1.0,\n"
            "BEHAVIOUR_LAWFULNESS>MUL: 0.6,\n"       # wild/disorganized
            "BEHAVIOUR_SANITY>MUL: 0.9,\n"
            "ROOM_HUNTER*>MUL: 1.4,\n"              # aerial hunters
            "ROOM_FARM*>MUL: 0.6,\n"                 # poor settled farmers
            "ROOM_MINE*>MUL: 0.7,\n"
            "ROOM_WORKSHOP*>MUL: 0.8,\n"
            "CIVIC_IMMIGRATION>MUL: 1.2,"
        ),
        "_design": "Fast, flighted cliff-nesting raiders. Superb mobility/dexterity + aerial hunting, but wild and poor at settled industry/farming.",
    },

    "Centaurs": {
        # EU4 (Centaur): plains nomads, cavalry/mobility, herders, free-spirited.
        "PLAYABLE": "true",
        "HEIGHT": "8", "WIDTH": "12", "BABY_DAYS": "12", "CHILD_DAYS": "85",
        "SLAVE_PRICE": "11", "SLAVE_PRICE_RECOVERY": "0.4", "RAID_MERCINARY": "1.25",
        "BIO_FILE_SPECIFIC": "",
        "POP_MAX": "0.7", "POP_GROWTH": "0.05",
        "CLIMATE": "COLD: 0.7,\nTEMPERATE: 1.0,\nHOT: 0.9,",
        "TERRAIN": "NONE: 1.8,\nFOREST: 0.6,\nMOUNTAIN: 0.2,",  # open plains
        "RESOURCE": "MEAT: 35,\nLEATHER: 20,",
        "BOOST": (
            "RELIGION*>ADD: -0.9,\n"
            "PHYSICS_RESISTANCE_COLD>ADD: 0.0,\n"
            "PHYSICS_RESISTANCE_HOT>ADD: 0.0,\n"
            "PHYSICS_DEATH_AGE>MUL: 1.2,\n"
            "PHYSICS_MASS>MUL: 1.8,\n"               # horse-bodied
            "PHYSICS_SPEED>MUL: 1.6,\n"              # fast runners
            "PHYSICS_ACCELERATION>MUL: 1.2,\n"
            "PHYSICS_STAMINA>MUL: 1.5,\n"
            "BATTLE_BLUNT_ATTACK>ADD: 20,\n"         # charge/trample
            "BATTLE_SLASH_ATTACK>ADD: 1.0,\n"
            "BATTLE_MORALE>MUL: 1.2,\n"
            "BATTLE_OFFENCE_SKILL>MUL: 1.2,\n"
            "BEHAVIOUR_LAWFULNESS>MUL: 0.6,\n"       # free-spirited
            "ROOM_PASTURE*>MUL: 1.4,\n"             # herders
            "ROOM_HUNTER*>MUL: 1.3,\n"
            "ROOM_FARM*>MUL: 1.0,\n"
            "ROOM_MINE*>MUL: 0.5,\n"                 # can't work tunnels
            "ROOM_WORKSHOP*>MUL: 0.85,"              # hard with hooves
        ),
        "_design": "Fast, powerful plains nomad-herders. Charging cavalry-bodies, great pastures/hunting/stamina. Can't mine, awkward at fine crafts.",
    },

    "Ogres": {
        # EU4 (Ogre): huge brutes, raw strength/labor, slow, simple.
        "PLAYABLE": "true",
        "HEIGHT": "10", "WIDTH": "12", "BABY_DAYS": "14", "CHILD_DAYS": "95",
        "SLAVE_PRICE": "13", "SLAVE_PRICE_RECOVERY": "0.4", "RAID_MERCINARY": "1.5",
        "BIO_FILE_SPECIFIC": "",
        "POP_MAX": "0.6", "POP_GROWTH": "0.04",
        "CLIMATE": "COLD: 0.9,\nTEMPERATE: 1.0,\nHOT: 0.7,",
        "TERRAIN": "MOUNTAIN: 1.5,\nFOREST: 0.8,\nNONE: 1.0,",
        "RESOURCE": "MEAT: 50,\nLEATHER: 25,",
        "BOOST": (
            "RELIGION*>ADD: -0.9,\n"
            "PHYSICS_RESISTANCE_COLD>ADD: 0.2,\n"
            "PHYSICS_RESISTANCE_HOT>ADD: 0.0,\n"
            "PHYSICS_DEATH_AGE>MUL: 1.0,\n"
            "PHYSICS_MASS>MUL: 2.5,\n"               # enormous
            "PHYSICS_SPEED>MUL: 0.9,\n"
            "PHYSICS_HEALTH>MUL: 2.5,\n"             # massive constitution
            "PHYSICS_STAMINA>MUL: 1.5,\n"
            "BATTLE_BLUNT_ATTACK>ADD: 60,\n"         # devastating
            "BATTLE_BLUNT_DEFENCE>ADD: 30,\n"
            "BATTLE_MORALE>MUL: 1.3,\n"
            "BEHAVIOUR_LAWFULNESS>MUL: 0.7,\n"
            "BEHAVIOUR_SANITY>MUL: 0.9,\n"
            "ROOM_UNIVERSITY*>MUL: 0.3,\n"           # simple-minded
            "ROOM_SCHOOL*>MUL: 0.4,\n"
            "ROOM_MINE*>MUL: 1.5,\n"                 # raw labor
            "ROOM_WOODCUTTER>MUL: 1.6,\n"
            "WORLD_POINT_WORKFORCE>MUL: 1.3,\n"      # heavy labor
            "ROOM_WORKSHOP*>MUL: 0.7,\n"             # clumsy with fine work
            "ROOM_FARM*>MUL: 0.9,\n"
            "ROOM_STOCKPILE>ADD: 8,"
        ),
        "_design": "Enormous brute laborers. Devastating in melee, unmatched heavy labor (mining/lumber), huge HP. Dumb, clumsy at crafts/scholarship.",
    },

    "Trolls": {
        # EU4 (Giantkind/Troll): regeneration, cold-dwelling, huge, primal.
        "PLAYABLE": "true",
        "HEIGHT": "11", "WIDTH": "13", "BABY_DAYS": "16", "CHILD_DAYS": "100",
        "SLAVE_PRICE": "13", "SLAVE_PRICE_RECOVERY": "0.35", "RAID_MERCINARY": "1.5",
        "BIO_FILE_SPECIFIC": "",
        "POP_MAX": "0.55", "POP_GROWTH": "0.035",
        "CLIMATE": "COLD: 1.4,\nTEMPERATE: 0.8,\nHOT: 0.3,",   # cold-dwelling
        "TERRAIN": "MOUNTAIN: 2.0,\nFOREST: 1.0,\nNONE: 0.5,",
        "RESOURCE": "MEAT: 55,\nLEATHER: 25,",
        "BOOST": (
            "RELIGION*>ADD: -0.9,\n"
            "PHYSICS_RESISTANCE_COLD>ADD: 0.5,\n"    # thrive in cold
            "PHYSICS_RESISTANCE_HOT>ADD: -0.4,\n"
            "PHYSICS_DEATH_AGE>MUL: 2.0,\n"
            "PHYSICS_MASS>MUL: 2.8,\n"
            "PHYSICS_SPEED>MUL: 0.9,\n"
            "PHYSICS_HEALTH>MUL: 3.0,\n"             # regeneration analog
            "PHYSICS_STAMINA>MUL: 2.0,\n"
            "BATTLE_BLUNT_ATTACK>ADD: 70,\n"
            "BATTLE_BLUNT_DEFENCE>ADD: 40,\n"
            "BATTLE_SLASH_DEFENCE>ADD: 3.0,\n"       # thick hide
            "BATTLE_MORALE>MUL: 1.4,\n"
            "BEHAVIOUR_LAWFULNESS>MUL: 0.5,\n"       # primal
            "BEHAVIOUR_SANITY>MUL: 0.85,\n"
            "ROOM_UNIVERSITY*>MUL: 0.25,\n"
            "ROOM_SCHOOL*>MUL: 0.3,\n"
            "ROOM_MINE*>MUL: 1.4,\n"
            "ROOM_WOODCUTTER>MUL: 1.7,\n"
            "WORLD_POINT_WORKFORCE>MUL: 1.4,\n"
            "ROOM_WORKSHOP*>MUL: 0.6,\n"
            "ROOM_FARM*>MUL: 0.7,\n"
            "ROOM_STOCKPILE>ADD: 10,"
        ),
        "_design": "Giant cold-dwelling regenerators. Toughest bodies in the game (huge HP/cold-res), devastating brawlers + heavy labor. Primal, near-useless at scholarship/crafts.",
    },

    "Ruinborn": {
        # EU4 (Ruinborn elf - Sarhaddim/Ynn): cursed/dragon-touched elves, magical, declined, harsh-land survivors.
        "PLAYABLE": "true",
        "HEIGHT": "6", "WIDTH": "8", "BABY_DAYS": "16", "CHILD_DAYS": "115",
        "SLAVE_PRICE": "12", "SLAVE_PRICE_RECOVERY": "0.4", "RAID_MERCINARY": "0.6",
        "BIO_FILE_SPECIFIC": "",
        "POP_MAX": "0.7", "POP_GROWTH": "0.035",
        "CLIMATE": "COLD: 0.6,\nTEMPERATE: 0.9,\nHOT: 1.1,",    # desert-ruin survivors
        "TERRAIN": "NONE: 1.3,\nMOUNTAIN: 0.5,\nFOREST: 0.5,",
        "RESOURCE": "MEAT: 25,\nLEATHER: 10,",
        "BOOST": (
            "RELIGION*>ADD: -0.9,\n"
            "PHYSICS_RESISTANCE_COLD>ADD: -0.2,\n"
            "PHYSICS_RESISTANCE_HOT>ADD: 0.3,\n"     # harsh-sun adapted
            "PHYSICS_DEATH_AGE>MUL: 2.5,\n"          # still long-lived elves
            "PHYSICS_MASS>MUL: 0.9,\n"
            "PHYSICS_REPRODUCTION_SPEED>MUL: 0.6,\n"
            "BATTLE_RANGED_BOW>MUL: 1.3,\n"
            "BATTLE_DEXTERITY>MUL: 1.2,\n"
            "BATTLE_MORALE>MUL: 1.1,\n"
            "BEHAVIOUR_SANITY>MUL: 1.2,\n"
            "CIVIC_INNOVATION>MUL: 1.5,\n"           # remnant magical knowledge
            "CIVIC_KNOWLEDGE>MUL: 1.5,\n"
            "ROOM_LABORATORY*>MUL: 1.4,\n"           # arcane heritage
            "ROOM_LIBRARY*>MUL: 1.3,\n"
            "ROOM_WORKSHOP_JEWELRY>MUL: 1.3,\n"
            "ROOM_WORKSHOP*>MUL: 1.15,\n"
            "ROOM_FARM*>MUL: 0.8,\n"                 # ruined homelands
            "ROOM_MINE*>MUL: 0.9,\n"
            "CIVIC_IMMIGRATION>MUL: 0.8,"
        ),
        "_design": "Fallen magical desert-elves of ruined empires. Long-lived, arcane/scholarly heritage (labs/libraries) + archery, but broken agriculture and insular.",
    },

    "Mechanim": {
        # EU4 (Mechanim): constructed beings, no breeding, production efficiency, build time, institutions, tireless.
        "PLAYABLE": "true",
        "HEIGHT": "6", "WIDTH": "9", "BABY_DAYS": "0", "CHILD_DAYS": "0",
        "ADULT_AT_DAY": "0",
        "SLAVE_PRICE": "15", "SLAVE_PRICE_RECOVERY": "0.0", "RAID_MERCINARY": "0.5",
        "SLEEPS": "false",                            # tireless constructs
        "BIO_FILE_SPECIFIC": "",
        "POP_MAX": "0.6", "POP_GROWTH": "0.0",        # assembled, not born
        "CLIMATE": "COLD: 1.0,\nTEMPERATE: 1.0,\nHOT: 1.0,",  # climate-agnostic
        "TERRAIN": "MOUNTAIN: 1.0,\nFOREST: 1.0,\nNONE: 1.0,",
        "RESOURCE": "ORE: 20,",                       # salvaged for metal
        "STATS_ON_SPAWN": "EDUCATION_EDUCATION: 1.0,",  # assembled fully-trained, like Dondorian
        "BOOST": (
            "RELIGION*>ADD: -0.5,\n"                  # less devout (constructs)
            "PHYSICS_RESISTANCE_COLD>ADD: 0.5,\n"     # unliving, weatherproof
            "PHYSICS_RESISTANCE_HOT>ADD: 0.5,\n"
            "PHYSICS_DEATH_AGE>MUL: 5.0,\n"           # don't age, just wear out
            "PHYSICS_MASS>MUL: 1.4,\n"
            "PHYSICS_REPRODUCTION_SPEED>MUL: 0,\n"    # cannot breed
            "PHYSICS_REPRODUCTION_AGE>MUL: 0,\n"
            "PHYSICS_HEALTH>MUL: 2.0,\n"
            "BATTLE_BLUNT_DEFENCE>ADD: 20,\n"         # metal frames
            "BATTLE_PIERCE_DEFENCE>ADD: 1.5,\n"
            "BATTLE_MORALE>MUL: 2.0,\n"               # fearless
            "BEHAVIOUR_LAWFULNESS>MUL: 2.0,\n"        # programmed obedience
            "BEHAVIOUR_SUBMISSION>MUL: 0.3,\n"
            "BEHAVIOUR_SANITY>MUL: 5.0,\n"            # no madness
            "RATES_HUNGER>MUL: 0.0,\n"                # no biological needs
            "RATES_THIRST>MUL: 0.0,\n"
            "CIVIC_INNOVATION>MUL: 1.5,\n"
            "ROOM_WORKSHOP*>MUL: 1.4,\n"              # tireless precision labor
            "ROOM_REFINER*>MUL: 1.4,\n"
            "ROOM_MINE*>MUL: 1.3,\n"
            "ROOM_FARM*>MUL: 0.6,\n"                  # don't intuit living things
            "ROOM_ORCHARD*>MUL: 0.6,\n"
            "CIVIC_IMMIGRATION>MUL: 0,"               # assembled, no immigration
        ),
        "_design": "Constructed tireless workers. Assembled fully-formed (no childhood/breeding), weatherproof, fearless, obedient, superb industry. Can't farm or immigrate; pop grows only by building them.",
    },
}
