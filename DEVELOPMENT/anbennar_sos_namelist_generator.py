#!/usr/bin/env python3
"""
Anbennar to Songs of Syx Namelist Generator
Extracts province names from EU4 data, classifies by culture/race, 
and generates SoS-formatted namelists with development-based prioritization.
"""

import os
import re
from pathlib import Path
from collections import defaultdict


class AnbennarNamelistGenerator:
    def __init__(self, output_dir):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Race groups (ordered as specified)
        self.races = [
            "Centaurs", "Dwarves", "Elves", "Firbolg", "Gnolls", "Gnomes", "Goblins",
            "Halflings", "Harimari", "Harpies", "Hobgoblins", "Humans",
            "Kobolds", "Lizardfolk", "Mechanim", "Ogres", "Orcs", "Ruinborn", "Trolls",
            "Lakes", "Oceans", "Wastelands"
        ]
        
        # Top-level culture GROUP -> race default mapping.
        # Explicit, verified against anb_cultures.txt structure (not inferred from naming patterns).
        self.group_to_race = {
            "anbennarian": "Humans",
            "alenic": "Humans",
            "businori": "Humans",
            "escanni": "Humans",  # except white_reachman -> Orcs (culture override)
            "dostanorian_g": "Humans",
            "kheteratan": "Gnolls",  # most of group -> Gnolls; tijarikheti/irsmahapan overridden to Harpies
            "lencori": "Elves",
            "reachman": "Humans",
            "halfling": "Halflings",
            "gnomish": "Gnomes",
            "gerudian": "Humans",  # except olavish -> Orcs (culture override)
            "giantkind": "Trolls",
            "elven": "Elves",  # except desert_elf -> Harpies (culture override)
            "dwarven": "Dwarves",
            "kobold": "Kobolds",
            "gnollish": "Gnolls",
            "orcish": "Orcs",  # except brown_orc -> Hobgoblins (culture override); several also duplicate to Dwarves
            "goblin": "Goblins",
            "bulwari": "Elves",  # exceptions: gelkar/kuzarami/masnsih/maqeti -> Harpies, bahari -> Goblins
            "harpy": "Harpies",
            "upper_raheni": "Hobgoblins",
            "middle_raheni": "Harimari",
            "south_raheni": "Harimari",
            "hobgoblin": "Hobgoblins",
            "wuhyun": "Hobgoblins",
            "harimari": "Harimari",
            "centaur": "Centaurs",
            "ogre": "Ogres",
            "triunic": "Centaurs",  # except kukatodic -> Firbolg (handled via culture override)
            "kheionai_ruinborn_elf": "Ruinborn",
            "eltibhari_ruinborn_elf": "Ruinborn",
            "devandi_ruinborn_elf": "Ruinborn",
            "north_ruinborn_elf": "Ruinborn",
            "eordan_ruinborn_elf": "Ruinborn",
            "south_ruinborn_elf": "Ruinborn",
            "harafic_ruinborn_elf": "Ruinborn",
            "effelai_ruinborn_elf": "Ruinborn",
            "degenerated_elf": "Wastelands",  # plague-touched elves -> Wastelands (not mechanical, unlike construct/undead)
            "construct": None,  # disregarded - mechanical
            "undead": None,     # disregarded - mechanical
            "amadian_ruinborn_elf": "Ruinborn",
            "taychendi_ruinborn_elf": "Ruinborn",
            "ynnic_ruinborn_elf": "Ruinborn",
            "ynnsman": "Humans",
            "trollsbayer": "Humans",
            "bom": "Harimari",  # except teplin -> Hobgoblins (culture override)
            "kai": "Humans",  # bokai (nested under kai) handled separately below
            "kelino": "Elves",
            "yanglam": "Humans",  # hujan (nested under yanglam) -> Harimari (culture override)
            "yan": "Harimari",  # except szitu/beikling/jiangszun -> Hobgoblins (culture override)
            "gowon": "Trolls",
            "khantaar": "Centaurs",
            "besholgi": "Trolls",
            "akasi": "Gnolls",
            "vurebindu": "Halflings",
            "irsukuba": "Gnolls",  # base group moves to Gnolls; specific cultures overridden below
            "west_sarhaly": "Gnolls",  # except jiromji -> Halflings (culture override)
            "mengi": "Humans",  # except metobesebi/ofehibi -> Harpies, talilibeti/sitewosi -> Trolls, yeteferen -> Harpies
            "lizardfolk": "Lizardfolk",
            "baashidi": "Humans",
            "inyaswarosa": "Lizardfolk",
            "khudi": "Trolls",  # only culture in group is anarkhudi -> Trolls
            "yenbenmirra": "Mechanim",
            "tagaala": "Mechanim",
            "yanacotle": "Mechanim",
            "anakue": "Mechanim",
            "utubodi": "Ogres",
            "tyvorkan": "Humans",
            "mechanim": "Mechanim",
            "holohana_culture_group": None,  # disregarded - mechanical
            # bokai is nested under "kai" group, not top-level, so it's not listed here -
            # handled via culture-level overrides below instead.
        }
        
        # Individual CULTURE overrides that take priority over their group's default race.
        self.culture_overrides = {
            "gelkar": "Harpies",          # bulwari group is Elves, but gelkar is Harpies
            "anbenncoster": "Elves",      # pulled out of anbennarian (Humans) into Elves
            "west_damerian": "Elves",     # pulled out of anbennarian (Humans) into Elves
            "east_damerian": "Elves",     # pulled out of anbennarian (Humans) into Elves
            "kukatodic": "Firbolg",       # triunic group is now Centaurs, but kukatodic is Firbolg
            "metobesebi": "Harpies",      # in mengi group (Humans)
            "ofehibi": "Harpies",         # in mengi group (Humans)
            "kudemtu": "Harpies",         # in irsukuba group (Gnolls)
            "gumzemo": "Harpies",         # in irsukuba group (Gnolls)
            "tijarikheti": "Harpies",     # in kheteratan group (Gnolls)
            "irsmahapan": "Harpies",      # in kheteratan group (Gnolls)
            "jiromji": "Halflings",       # in west_sarhaly group (Gnolls)
            "echenka": "Trolls",          # in irsukuba group (Gnolls)
            "ikilshebe": "Lizardfolk",    # in irsukuba group (Gnolls) - matches inyaswarosa's full move
            "szitu": "Hobgoblins",        # in yan group (Harimari)
            "beikling": "Hobgoblins",     # in yan group (Harimari)
            "jiangszun": "Hobgoblins",    # in yan group (Harimari)
            "talilibeti": "Trolls",       # in mengi group (Humans)
            "sitewosi": "Trolls",         # in mengi group (Humans)
            "teplin": "Hobgoblins",       # in bom group (Harimari)
            "sikai": "Hobgoblins",        # culture in kai group (Humans)
            "bokai": "Harimari",          # culture in kai group (Humans)
            "white_reachman": "Orcs",     # the escanni-group version specifically (not white_reachman_r)
            "olavish": "Orcs",            # in gerudian group (Humans)
            "brown_orc": "Hobgoblins",    # in orcish group
            "bahari": "Goblins",          # in bulwari group (Elves)
            "kuzarami": "Harpies",        # in bulwari group (Elves)
            "yeteferen": "Harpies",       # in mengi group (Humans)
            "desert_elf": "Harpies",      # in elven group (Elves)
            "masnsih": "Harpies",         # in bulwari group (Elves)
            "maqeti": "Harpies",          # in bulwari group (Elves)
        }
        
        # Orc cultures whose names should additionally be duplicated into Dwarves
        # (after global dedup), since these cultures share significant territory with dwarves.
        self.orc_dwarf_duplicate_cultures = {
            "cave_goblin", "manhunter_orc", "blooded_orc", "moltenbrand_orc",
            "cavelurker_orc", "skull_orc", "black_orc", "highhold_orc",
        }
        
        # Initialize data structures
        self.province_names = {}  # ID -> name
        self.province_data = {}   # ID -> {culture, development, is_water_type}
        self.culture_to_race = {}  # culture -> race
        self.disregarded_cultures = set()  # cultures intentionally excluded (mechanical groups)
        self.named_provinces = defaultdict(lambda: defaultdict(list))  # race -> {province_id: [name, development]}
        self.dedup_names = set()  # Global deduplication tracker
        
        # Water type mappings
        self.sea_provinces = set()
        self.lake_provinces = set()
        self.wasteland_provinces = set()
    
    def load_cultures(self, culture_file):
        """Parse anb_cultures.txt to build culture -> race mapping using explicit group/culture tables."""
        print(f"\nLoading cultures from {culture_file}...")
        
        with open(culture_file, 'r', encoding='cp1252') as f:
            lines = f.readlines()
        
        current_group = None
        unmapped_groups = set()
        
        for line in lines:
            # Strip trailing \r\n but preserve leading tabs for indent detection
            line = line.rstrip('\r\n')
            stripped = line.strip()
            
            if not stripped or stripped.startswith('#'):
                continue
            
            # Top-level group: no leading whitespace, "name = {"
            if not line.startswith('\t') and not line.startswith(' '):
                match = re.match(r'(\w+)\s*=\s*\{', line)
                if match:
                    current_group = match.group(1)
                    if current_group not in self.group_to_race:
                        unmapped_groups.add(current_group)
                continue
            
            # Individual culture: exactly one tab/indent level, "name = {"
            # (two+ tabs means we're inside a culture's sub-block like dynasty_names)
            if (line.startswith('\t') and not line.startswith('\t\t')) or \
               (line.startswith(' ') and not line.startswith('  \t') and line.count('\t') == 0):
                match = re.match(r'\t(\w+)\s*=\s*\{', line)
                if match:
                    culture_name = match.group(1)
                    
                    # Determine race: culture-level override takes priority over group default
                    if culture_name in self.culture_overrides:
                        race = self.culture_overrides[culture_name]
                        self.culture_to_race[culture_name] = race
                    elif current_group in self.group_to_race:
                        group_race = self.group_to_race[current_group]
                        if group_race is None:
                            # Group is intentionally disregarded (mechanical, e.g. construct/undead)
                            self.disregarded_cultures.add(culture_name)
                        else:
                            self.culture_to_race[culture_name] = group_race
                    # else: current_group itself is unmapped (not in group_to_race at all) -
                    # culture_name is left out of both dicts, so it naturally falls through
                    # to the Wastelands catchall in classify_provinces().
        
        if unmapped_groups:
            print(f"  ⚠ WARNING: Found {len(unmapped_groups)} unmapped culture groups: {sorted(unmapped_groups)}")
        
        print(f"✓ Loaded {len(self.culture_to_race)} cultures across {len(set(self.culture_to_race.values()))} races "
              f"({len(self.disregarded_cultures)} disregarded)")
    
    
    def load_localization(self, loc_file):
        """Parse province localization YML file."""
        print(f"Loading localization from {loc_file}...")
        
        with open(loc_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        for line in lines:
            # Match PROV{ID}:0 "Name" pattern
            match = re.match(r'\s*PROV(\d+):0\s+"(.+)"', line)
            if match:
                prov_id = int(match.group(1))
                name = match.group(2)
                
                # Strip EU4's disambiguation suffix, e.g. "Dwarovrod | 1 |" -> "Dwarovrod"
                name = re.sub(r'\s*\|\s*\d+\s*\|\s*$', '', name).strip()
                
                self.province_names[prov_id] = name
        
        print(f"✓ Loaded {len(self.province_names)} province names")
    
    def load_default_map(self, map_file):
        """Parse default.map to identify sea, lake, and wasteland provinces."""
        print(f"Loading map data from {map_file}...")
        
        with open(map_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Parse sea_starts = { ... }
        sea_match = re.search(r'sea_starts\s*=\s*\{\s*([^}]+)\}', content)
        if sea_match:
            ids = re.findall(r'\d+', sea_match.group(1))
            self.sea_provinces = set(int(id) for id in ids)
        
        # Parse lakes = { ... }
        lakes_match = re.search(r'lakes\s*=\s*\{\s*([^}]+)\}', content)
        if lakes_match:
            ids = re.findall(r'\d+', lakes_match.group(1))
            self.lake_provinces = set(int(id) for id in ids)
        
        # Parse wastelands = { ... }
        waste_match = re.search(r'wastelands\s*=\s*\{\s*([^}]+)\}', content)
        if waste_match:
            ids = re.findall(r'\d+', waste_match.group(1))
            self.wasteland_provinces = set(int(id) for id in ids)
        
        print(f"✓ Loaded water data: {len(self.sea_provinces)} seas, {len(self.lake_provinces)} lakes, {len(self.wasteland_provinces)} wastelands")
    
    def load_province_files(self, provinces_dir):
        """Load all province definition files and extract culture + development."""
        print(f"Loading province files from {provinces_dir}...")
        
        provinces_path = Path(provinces_dir)
        count = 0
        
        for file in provinces_path.glob("*.txt"):
            # Extract ID from filename (first number)
            match = re.match(r'(\d+)', file.name)
            if not match:
                continue
            
            prov_id = int(match.group(1))
            
            # Skip if not in localization
            if prov_id not in self.province_names:
                continue
            
            try:
                with open(file, 'r', encoding='cp1252', errors='ignore') as f:
                    content = f.read()
                
                # Extract culture
                culture_match = re.search(r'culture\s*=\s*(\w+)', content)
                culture = culture_match.group(1) if culture_match else None
                
                # Extract development values
                tax = self._extract_value(content, 'base_tax')
                production = self._extract_value(content, 'base_production')
                manpower = self._extract_value(content, 'base_manpower')
                development = tax + production + manpower
                
                self.province_data[prov_id] = {
                    'culture': culture,
                    'development': development,
                    'name': self.province_names[prov_id]
                }
                
                count += 1
                if count % 100 == 0:
                    print(f"  Processed {count} provinces...")
            
            except Exception as e:
                print(f"  Warning: Error reading {file}: {e}")
        
        print(f"✓ Total provinces processed: {count}")
    
    def _extract_value(self, content, key):
        """Extract numeric value from province file."""
        match = re.search(rf'{key}\s*=\s*(\d+)', content)
        return int(match.group(1)) if match else 0
    
    def classify_provinces(self):
        """Classify each province by race based on culture and water types.
        
        Anything that doesn't resolve to a real race (no culture mapping found,
        and not sea/lake/wasteland per default.map) falls into Wastelands as a
        catchall - UNLESS the culture is explicitly marked as disregarded
        (mechanical groups like construct/undead/degenerated_elf), in which case
        it's dropped entirely.
        """
        print("Classifying provinces...")
        
        classified_count = 0
        disregarded_count = 0
        catchall_count = 0
        
        for prov_id, data in self.province_data.items():
            name = data['name']
            development = data['development']
            culture = data['culture']
            
            race = None
            is_disregarded = False
            
            # Determine race based on culture
            if culture:
                if culture in self.culture_to_race:
                    race = self.culture_to_race[culture]
                elif culture in self.disregarded_cultures:
                    is_disregarded = True
            
            # If no culture, or culture didn't resolve, check water/wasteland-per-map
            if not race and not is_disregarded:
                if prov_id in self.sea_provinces:
                    race = "Oceans"
                elif prov_id in self.lake_provinces:
                    race = "Lakes"
                elif prov_id in self.wasteland_provinces:
                    race = "Wastelands"
            
            # Explicitly disregarded (mechanical cultures) -> drop entirely
            if is_disregarded:
                disregarded_count += 1
                continue
            
            # Still nothing? Catchall into Wastelands (unmapped culture, or no
            # culture at all and not flagged as sea/lake/wasteland in default.map)
            if not race:
                race = "Wastelands"
                catchall_count += 1
            
            # Add to named_provinces with development score
            self.named_provinces[race][prov_id] = {
                'name': name,
                'development': development
            }
            
            classified_count += 1
        
        print(f"✓ Classified {classified_count} provinces "
              f"({catchall_count} into Wastelands catchall, {disregarded_count} disregarded)")
    
    def load_culture_specific_namelists(self, cultures_dir):
        """Load culture-specific namelist files and append to appropriate races."""
        print(f"Loading culture-specific namelists from {cultures_dir}...")
        
        cultures_path = Path(cultures_dir)
        count = 0
        skipped = 0
        
        for file in cultures_path.glob("*.txt"):
            culture_name = file.stem  # filename without extension
            
            # Match culture to race
            race = self.culture_to_race.get(culture_name)
            if not race:
                skipped += 1
                continue
            
            if race in ["Lakes", "Oceans", "Wastelands"]:
                skipped += 1
                continue
            
            try:
                with open(file, 'r', encoding='cp1252', errors='ignore') as f:
                    lines = f.readlines()
                
                for line in lines:
                    # Match ID = "Name" pattern, skip comments and regions
                    if line.strip().startswith('#') or ':' in line:
                        continue
                    
                    match = re.match(r'\s*(\d+)\s*=\s*"(.+)"', line)
                    if match:
                        prov_id = int(match.group(1))
                        name = match.group(2)
                        name = re.sub(r'\s*\|\s*\d+\s*\|\s*$', '', name).strip()
                        
                        # Look up the real development for this province ID.
                        # Falls back to 0 if the province wasn't found in province_data
                        # (e.g. missing province file), so it still gets included but
                        # sorts behind anything with known development.
                        if prov_id in self.province_data:
                            development = self.province_data[prov_id]['development']
                        else:
                            development = 0
                        
                        self.named_provinces[race][prov_id] = {
                            'name': name,
                            'development': development
                        }
                        count += 1
            
            except Exception as e:
                print(f"  Warning: Error reading {file}: {e}")
        
        print(f"✓ Loaded {count} culture-specific names ({skipped} files skipped)")
    
    def build_namelists(self):
        """Build final namelists with deduplication and prioritization.
        
        Wastelands is uncapped and also acts as a final catch-all: every other
        race's 512-overflow (deprio) names get merged into it too, in addition
        to those deprio lists still being output on their own.
        """
        print("Building namelists with prioritization...")
        
        output = {}
        total_names = 0
        total_deprio = 0
        wasteland_overflow_additions = []
        
        for race in self.races:
            if race not in self.named_provinces or not self.named_provinces[race]:
                output[race] = []
                continue
            
            # Sort by development (highest first), then by name for stability
            sorted_entries = sorted(
                self.named_provinces[race].items(),
                key=lambda x: (-x[1]['development'], x[1]['name'])
            )
            
            main_list = []
            deprio_list = []
            
            for prov_id, data in sorted_entries:
                name = data['name']
                
                # Skip duplicates globally
                if name in self.dedup_names:
                    continue
                
                self.dedup_names.add(name)
                
                # SoS struggles to display names 11+ characters long. Route long
                # names straight to deprio overflow, regardless of whether the
                # main list has hit its 512 cap yet. Wastelands is uncapped, but
                # the length restriction still applies to it.
                too_long = len(name) >= 11
                
                if race == "Wastelands":
                    main_list.append(name)
                elif too_long:
                    deprio_list.append(name)
                elif len(main_list) < 512:
                    main_list.append(name)
                else:
                    deprio_list.append(name)
            
            output[race] = main_list
            total_names += len(main_list)
            
            # Create deprio list if needed (Wastelands never produces one, since uncapped)
            if deprio_list:
                output[f"{race}_deprio"] = deprio_list
                total_deprio += len(deprio_list)
                wasteland_overflow_additions.extend(deprio_list)
        
        # Fold every race's deprio overflow into Wastelands as well (uncapped,
        # additive - these names remain ALSO present in their own {race}_deprio list).
        if wasteland_overflow_additions:
            output.setdefault("Wastelands", [])
            output["Wastelands"].extend(wasteland_overflow_additions)
        
        # Duplicate names from specific orc cultures into Dwarves, since they share
        # significant territory. This happens AFTER global dedup, using each
        # culture's own province names directly (not the deduped pool), and does
        # NOT consume from self.dedup_names - these are intentional duplicates.
        orc_dwarf_names = []
        for prov_id, data in self.province_data.items():
            culture = data.get('culture')
            if culture in self.orc_dwarf_duplicate_cultures:
                orc_dwarf_names.append((data['development'], data['name'], prov_id))
        
        if orc_dwarf_names:
            # Sort by development descending, same convention as everywhere else
            orc_dwarf_names.sort(key=lambda x: (-x[0], x[1]))
            dupe_names = []
            seen_in_dupe = set()
            for development, name, prov_id in orc_dwarf_names:
                if name in seen_in_dupe:
                    continue
                seen_in_dupe.add(name)
                dupe_names.append(name)
            
            output.setdefault("Dwarves", [])
            output["Dwarves"].extend(dupe_names)
            print(f"  Duplicated {len(dupe_names)} names from orc-shared cultures into Dwarves")
        
        print(f"✓ Built namelists: {total_names} primary names, {total_deprio} deprioritized "
              f"({len(wasteland_overflow_additions)} folded into Wastelands)")
        return output
    
    def output_namelists(self, namelists):
        """Generate output file in SoS format."""
        print("Generating output files...")
        
        output_file = self.output_dir / "anbennar_namelists.txt"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            for race, names in namelists.items():
                if not names:
                    continue
                
                f.write(f"{race}: [\n")
                for name in names:
                    f.write(f'\t"{name}",\n')
                f.write("]\n\n")
        
        print(f"✓ Output written to {output_file}")
        
        # Also generate a summary
        summary_file = self.output_dir / "namelist_summary.txt"
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write("Anbennar SoS Namelist Summary\n")
            f.write("=" * 60 + "\n\n")
            
            for race in self.races:
                count = len(namelists.get(race, []))
                deprio_count = len(namelists.get(f"{race}_deprio", []))
                total = count + deprio_count
                
                if total == 0:
                    continue
                
                f.write(f"{race:15} {count:4} names")
                if deprio_count:
                    f.write(f" ({deprio_count} deprioritized)")
                f.write(f" (Total: {total})\n")
        
        print(f"✓ Summary written to {summary_file}")
    
    def run(self, culture_file, loc_file, map_file, provinces_dir, cultures_dir):
        """Execute the full pipeline."""
        print("\n" + "=" * 70)
        print("ANBENNAR TO SONGS OF SYX NAMELIST GENERATOR")
        print("=" * 70)
        
        try:
            # Load data
            self.load_cultures(culture_file)
            self.load_localization(loc_file)
            self.load_default_map(map_file)
            self.load_province_files(provinces_dir)
            
            # Process
            self.classify_provinces()
            self.load_culture_specific_namelists(cultures_dir)
            
            # Generate output
            namelists = self.build_namelists()
            self.output_namelists(namelists)
            
            print("\n" + "=" * 70)
            print("✓ GENERATION COMPLETE!")
            print("=" * 70 + "\n")
            
        except Exception as e:
            print(f"\n✗ ERROR: {e}\n")
            raise


def prompt_for_path(prompt_text, is_file=True):
    """Prompt user for a file or directory path with validation."""
    while True:
        path = input(prompt_text).strip()
        
        # Expand user home directory
        path = os.path.expanduser(path)
        
        p = Path(path)
        if is_file:
            if p.is_file():
                return path
            else:
                print(f"✗ File not found: {path}")
        else:
            if p.is_dir():
                return path
            else:
                print(f"✗ Directory not found: {path}")


def main():
    print("\n" + "=" * 70)
    print("ANBENNAR TO SONGS OF SYX NAMELIST GENERATOR - Setup")
    print("=" * 70 + "\n")
    
    print("Please provide the paths to the required files and directories.")
    print("You can use ~ for your home directory.\n")
    
    # Get output directory
    output_dir = prompt_for_path(
        "Output directory (where to save results): ",
        is_file=False
    )
    
    # Get input files
    culture_file = prompt_for_path(
        "Path to anb_cultures.txt: ",
        is_file=True
    )
    
    loc_file = prompt_for_path(
        "Path to prov_names_l_english.yml: ",
        is_file=True
    )
    
    map_file = prompt_for_path(
        "Path to default.map: ",
        is_file=True
    )
    
    provinces_dir = prompt_for_path(
        "Path to provinces directory: ",
        is_file=False
    )
    
    cultures_dir = prompt_for_path(
        "Path to cultures/namelists directory: ",
        is_file=False
    )
    
    # Confirm and run
    print("\n" + "-" * 70)
    print("Configuration:")
    print(f"  Output:      {output_dir}")
    print(f"  Cultures:    {culture_file}")
    print(f"  Loc:         {loc_file}")
    print(f"  Map:         {map_file}")
    print(f"  Provinces:   {provinces_dir}")
    print(f"  Namelists:   {cultures_dir}")
    print("-" * 70 + "\n")
    
    confirm = input("Start generation? (y/n): ").strip().lower()
    if confirm != 'y':
        print("Cancelled.")
        return
    
    # Run generator
    generator = AnbennarNamelistGenerator(output_dir)
    generator.run(culture_file, loc_file, map_file, provinces_dir, cultures_dir)


if __name__ == "__main__":
    main()
