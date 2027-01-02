from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

import engine
import style_samples
from validate import validate_file, wcag_contrast_ratio

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = REPO_ROOT / "skill" / "youyang-ppt"
PRESET_DIR = SKILL_DIR / "references" / "style-presets"
STYLES_DNA_DIR = SKILL_DIR / "references" / "styles"
SAMPLES_SCRIPT = SKILL_DIR / "scripts" / "style_samples.py"

FLAGSHIP_NAMES = (
    "keynote-apple",
    "editorial-magazine",
    "swiss-data",
    "cn-launch-stage",
    "ink-space",
    "riso-duotone",
    "woodcut",
    "clear-manual",
    "papercut",
    "art-deco",
    "bauhaus",
    "qinglv",
    "metro",
    "pixel",
    "glass",
    "comic",
    "stitch",
    "botanic",
    "hanzi",
    "colossus",
    "ribbon",
    "linefield",
    "typescale",
    "figureground",
    "longshadow",
    "modular",
    "strata",
    "balance",
    "slip",
    "taper",
    "paperlight",
    "guilloche",
    "starchart",
    "porcelain",
    "cutaway",
    "nacre",
    "surge",
    "marble",
    "tenon",
    "puppet",
    "cyanotype",
    "caisson",
    "garden",
    "movement",
    "neon",
    "bamboo",
    "flock",
    "still",
    "pool",
    "alpine",
    "cake",
    "matchstick",
    "terrace",
    "fan",
    "deepsea",
    "bookshelf",
    "umbrella",
    "chess",
    "stamp",
    "kite",
    "vinyl",
    "flapboard",
    "tangram",
    "harbor",
    "lantern",
    "flask",
    "steamer",
    "cabinet",
    "piano",
    "honeycomb",
    "ferris",
    "gacha",
    "domino",
    "billiards",
    "lighthouse",
    "zipper",
    "pencil",
    "sushi",
    "hourglass",
    "archery",
    "balloon",
    "blocktower",
    "dolls",
    "knit",
    "parking",
    "ice",
    "toothpaste",
    "abacus",
    "bowling",
    "laundry",
    "suitcase",
    "eggs",
    "elevator",
    "jigsaw",
    "train",
    "bucket",
    "keys",
    "plug",
    "giraffe",
    "snowball",
    "piggy",
    "lights",
    "octopus",
    "magnet",
    "snail",
    "chameleon",
    "ants",
    "owl",
    "coffee",
    "kangaroo",
    "parachute",
    "torn",
    "opart",
    "thermal",
    "pointillist",
    "scanner",
    "receipt",
    "lightroom",
    "constructivist",
    "memphis",
    "dotlink",
    "maze",
    "origami",
    "impossible",
    "kaleido",
    "popups",
    "doubleexp",
    "clippings",
    "exploded",
    "blackout",
    "clueboard",
    "tarot",
    "scratch",
    "pipes",
    "amphora",
    "opera",
    "treering",
    "coaster",
    "butterflies",
    "rocket",
    "disco",
    "zengarden",
    "radarscope",
    "blackboard",
    "stickies",
    "fossil",
    "mahjong",
)

LEGACY_NAMES = (
    "swiss-minimal",
    "warm-editorial",
    "dark-tech",
    "soft-modern",
    "photo-magazine",
    "academic-clarity",
    "keynote-launch",
    "warm-humanist",
)

ALL_PRESET_NAMES = FLAGSHIP_NAMES + LEGACY_NAMES

EXPECTED_FLAGSHIP = {
    "riso-duotone": {
        "visual_style": "zine",
        "mode": "narrative",
        "bg": "#F6EFE2",
        "text": "#2A3FC4",
        "muted": "#2A3FC4",
        "accent": "#FF6452",
        "surface": "#FBE3D6",
        "border": "#BFC2E0",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "material",
        "dna_doc": "references/styles/riso-duotone.md",
    },
    "woodcut": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F3ECDD",
        "text": "#1A1714",
        "muted": "#5C5348",
        "accent": "#B4281E",
        "surface": "#E6DAC3",
        "border": "#CFC2A8",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/woodcut.md",
    },
    "clear-manual": {
        "visual_style": "blueprint",
        "mode": "instructional",
        "bg": "#F2F6F7",
        "text": "#12324A",
        "muted": "#4A6678",
        "accent": "#F2581B",
        "surface": "#DDE8ED",
        "border": "#B7CBD6",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "material",
        "dna_doc": "references/styles/clear-manual.md",
    },
    "papercut": {
        "visual_style": "paper-cut",
        "mode": "narrative",
        "bg": "#FBF1DE",
        "text": "#1B2742",
        "muted": "#1B2742",
        "accent": "#E2452C",
        "surface": "#F7B731",
        "border": "#1F6A4B",
        "latin": "Noto Sans SC",
        "cjk": "Noto Sans SC",
        "motion": "material",
        "dna_doc": "references/styles/papercut.md",
    },
    "art-deco": {
        "visual_style": "vintage-poster",
        "mode": "showcase",
        "bg": "#0F3B34",
        "text": "#F6EAD0",
        "muted": "#F6EAD0",
        "accent": "#DDB25A",
        "surface": "#8C2232",
        "border": "#558C7B",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "apple",
        "dna_doc": "references/styles/art-deco.md",
    },
    "bauhaus": {
        "visual_style": "swiss-minimal",
        "mode": "showcase",
        "bg": "#F0ECE2",
        "text": "#16161A",
        "muted": "#16161A",
        "accent": "#D8321F",
        "surface": "#F2B81B",
        "border": "#1F4E9E",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "material",
        "dna_doc": "references/styles/bauhaus.md",
    },
    "qinglv": {
        "visual_style": "ink-wash",
        "mode": "narrative",
        "bg": "#E9D8B0",
        "text": "#12333F",
        "muted": "#12333F",
        "accent": "#1E5C8C",
        "surface": "#86AE86",
        "border": "#C9A565",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/qinglv.md",
    },
    "metro": {
        "visual_style": "soft-rounded",
        "mode": "narrative",
        "bg": "#F6F5F0",
        "text": "#1A1C20",
        "muted": "#1A1C20",
        "accent": "#D62A2A",
        "surface": "#FFFFFF",
        "border": "#B9BBB8",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "material",
        "dna_doc": "references/styles/metro.md",
    },
    "pixel": {
        "visual_style": "pixel-art",
        "mode": "narrative",
        "bg": "#191A3D",
        "text": "#FFF4D6",
        "muted": "#FFF4D6",
        "accent": "#FF4D5E",
        "surface": "#2B2D63",
        "border": "#A8603A",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "material",
        "dna_doc": "references/styles/pixel.md",
    },
    "glass": {
        "visual_style": "swiss-minimal",
        "mode": "showcase",
        "bg": "#17161C",
        "text": "#F1E9D2",
        "muted": "#F1E9D2",
        "accent": "#FFAE1A",
        "surface": "#2B3A8C",
        "border": "#8E9096",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "material",
        "dna_doc": "references/styles/glass.md",
    },
    "comic": {
        "visual_style": "brutalist",
        "mode": "narrative",
        "bg": "#FFFCF2",
        "text": "#111114",
        "muted": "#5E5E68",
        "accent": "#E0006B",
        "surface": "#ECEBEF",
        "border": "#111114",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "material",
        "dna_doc": "references/styles/comic.md",
    },
    "stitch": {
        "visual_style": "sketch-notes",
        "mode": "narrative",
        "bg": "#EADFC8",
        "text": "#1E2E55",
        "muted": "#4A5B7C",
        "accent": "#B23A1C",
        "surface": "#F7F0E0",
        "border": "#1E2E55",
        "latin": "Noto Serif SC",
        "cjk": "LXGW WenKai Lite",
        "motion": "material",
        "dna_doc": "references/styles/stitch.md",
    },
    "botanic": {
        "visual_style": "editorial",
        "mode": "narrative",
        "bg": "#EEF1E6",
        "text": "#1F2F28",
        "muted": "#1F2F28",
        "accent": "#C92B17",
        "surface": "#FBFBF4",
        "border": "#8FA38F",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "material",
        "dna_doc": "references/styles/botanic.md",
    },
    "hanzi": {
        "visual_style": "brutalist",
        "mode": "showcase",
        "bg": "#D8EE3C",
        "text": "#12130F",
        "muted": "#12130F",
        "accent": "#C3001F",
        "surface": "#BDD32C",
        "border": "#12130F",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "apple",
        "dna_doc": "references/styles/hanzi.md",
    },
    "colossus": {
        "visual_style": "vintage-poster",
        "mode": "showcase",
        "bg": "#BE1E10",
        "text": "#FFF6E6",
        "muted": "#FFF6E6",
        "accent": "#FFDB57",
        "surface": "#8C1208",
        "border": "#8C1208",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "apple",
        "dna_doc": "references/styles/colossus.md",
    },
    "ribbon": {
        "visual_style": "paper-cut",
        "mode": "showcase",
        "bg": "#F8C6D2",
        "text": "#062A1E",
        "muted": "#062A1E",
        "accent": "#F2592C",
        "surface": "#FFFFFF",
        "border": "#D9909F",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "material",
        "dna_doc": "references/styles/ribbon.md",
    },
    "linefield": {
        "visual_style": "swiss-minimal",
        "mode": "narrative",
        "bg": "#E6E2F0",
        "text": "#2A1A5E",
        "muted": "#2A1A5E",
        "accent": "#B82B00",
        "surface": "#F6F4FA",
        "border": "#A79CCB",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "apple",
        "dna_doc": "references/styles/linefield.md",
    },
    "typescale": {
        "visual_style": "brutalist",
        "mode": "showcase",
        "bg": "#1F35E0",
        "text": "#FFFFFF",
        "muted": "#E3E7FF",
        "accent": "#FFE11A",
        "surface": "#1626A8",
        "border": "#A9B5FF",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "apple",
        "dna_doc": "references/styles/typescale.md",
    },
    "figureground": {
        "visual_style": "vintage-poster",
        "mode": "showcase",
        "bg": "#9FE0C5",
        "text": "#0C2A24",
        "muted": "#1F5A4B",
        "accent": "#FF5636",
        "surface": "#D3F3E5",
        "border": "#0C2A24",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "material",
        "dna_doc": "references/styles/figureground.md",
    },
    "longshadow": {
        "visual_style": "vintage-poster",
        "mode": "showcase",
        "bg": "#F6A21A",
        "text": "#3A1240",
        "muted": "#3A1240",
        "accent": "#8CF0D0",
        "surface": "#FFF3DC",
        "border": "#3A1240",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "apple",
        "dna_doc": "references/styles/longshadow.md",
    },
    "modular": {
        "visual_style": "swiss-minimal",
        "mode": "showcase",
        "bg": "#4A0F2E",
        "text": "#FFF1DC",
        "muted": "#FFF1DC",
        "accent": "#FF6B1A",
        "surface": "#742C50",
        "border": "#742C50",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "material",
        "dna_doc": "references/styles/modular.md",
    },
    "strata": {
        "visual_style": "vintage-poster",
        "mode": "showcase",
        "bg": "#F0B489",
        "text": "#170503",
        "muted": "#532010",
        "accent": "#35D9C0",
        "surface": "#FFEBD6",
        "border": "#AC4D27",
        "latin": "Inter",
        "cjk": "Noto Serif SC",
        "motion": "material",
        "dna_doc": "references/styles/strata.md",
    },
    "balance": {
        "visual_style": "swiss-minimal",
        "mode": "showcase",
        "bg": "#8FC9EA",
        "text": "#13233F",
        "muted": "#2B4469",
        "accent": "#C92012",
        "surface": "#FFF6E4",
        "border": "#7299B0",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "material",
        "dna_doc": "references/styles/balance.md",
    },
    "slip": {
        "visual_style": "swiss-minimal",
        "mode": "showcase",
        "bg": "#C9D1D4",
        "text": "#11171C",
        "muted": "#3E484E",
        "accent": "#FF4B1F",
        "surface": "#F5F7F6",
        "border": "#97A3A8",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "material",
        "dna_doc": "references/styles/slip.md",
    },
    "taper": {
        "visual_style": "swiss-minimal",
        "mode": "showcase",
        "bg": "#0B5A62",
        "text": "#F6EBD2",
        "muted": "#CFE3DC",
        "accent": "#FF7D5C",
        "surface": "#06343A",
        "border": "#29757B",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "material",
        "dna_doc": "references/styles/taper.md",
    },
    "paperlight": {
        "visual_style": "paper-cut",
        "mode": "narrative",
        "bg": "#FBEFE0",
        "text": "#5A1F33",
        "muted": "#7A2B40",
        "accent": "#B14447",
        "surface": "#F9DCC0",
        "border": "#EC9670",
        "latin": "Inter",
        "cjk": "Noto Serif SC",
        "motion": "material",
        "dna_doc": "references/styles/paperlight.md",
    },
    "guilloche": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F1F2E8",
        "text": "#17463B",
        "muted": "#356D5C",
        "accent": "#A63A2A",
        "surface": "#E3E8DA",
        "border": "#9DB8AB",
        "latin": "Inter",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/guilloche.md",
    },
    "starchart": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#0F1B36",
        "text": "#F6EBD0",
        "muted": "#9AA8CC",
        "accent": "#FF8A5B",
        "surface": "#1A2A50",
        "border": "#D9B66E",
        "latin": "Inter",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/starchart.md",
    },
    "porcelain": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F1F4F3",
        "text": "#1B3987",
        "muted": "#46649F",
        "accent": "#C2402C",
        "surface": "#DFE8F4",
        "border": "#B4C8E8",
        "latin": "Inter",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/porcelain.md",
    },
    "cutaway": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#1F2B4D",
        "text": "#FFF6E3",
        "muted": "#B7BFD8",
        "accent": "#FFD978",
        "surface": "#33426F",
        "border": "#46557F",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "material",
        "dna_doc": "references/styles/cutaway.md",
    },
    "nacre": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#130E0D",
        "text": "#F6E9CC",
        "muted": "#B9A98A",
        "accent": "#D0A650",
        "surface": "#241A18",
        "border": "#4A3A33",
        "latin": "Inter",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/nacre.md",
    },
    "surge": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F2E6CC",
        "text": "#12263F",
        "muted": "#4C6076",
        "accent": "#B93226",
        "surface": "#FAF3E3",
        "border": "#8DB7C3",
        "latin": "Inter",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/surge.md",
    },
    "marble": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F3EAD8",
        "text": "#17264A",
        "muted": "#565C6C",
        "accent": "#B8352A",
        "surface": "#FBF5E8",
        "border": "#C9BB9C",
        "latin": "Inter",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/marble.md",
    },
    "tenon": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F2EADB",
        "text": "#2B211B",
        "muted": "#6B5B4B",
        "accent": "#B23A24",
        "surface": "#E6DAC3",
        "border": "#D2C2A4",
        "latin": "Inter",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/tenon.md",
    },
    "puppet": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F9E8C2",
        "text": "#2A1510",
        "muted": "#6E4A30",
        "accent": "#B92B22",
        "surface": "#F6D58E",
        "border": "#D9B06A",
        "latin": "Inter",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/puppet.md",
    },
    "cyanotype": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F2EEE2",
        "text": "#0E2F52",
        "muted": "#3F5E79",
        "accent": "#123F6D",
        "surface": "#C6D8E4",
        "border": "#B9CBD6",
        "latin": "Inter",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/cyanotype.md",
    },
    "caisson": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#E9D6B4",
        "text": "#33201B",
        "muted": "#6A4C36",
        "accent": "#A33D2A",
        "surface": "#DFC79D",
        "border": "#C7A875",
        "latin": "Inter",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/caisson.md",
    },
    "garden": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F5F2EA",
        "text": "#28302F",
        "muted": "#5A6462",
        "accent": "#B93622",
        "surface": "#E2E8DE",
        "border": "#A9B3AC",
        "latin": "Inter",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/garden.md",
    },
    "movement": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#E3E7EA",
        "text": "#18202C",
        "muted": "#4E5A66",
        "accent": "#AE1838",
        "surface": "#CDD5DA",
        "border": "#A7B3BB",
        "latin": "Inter",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/movement.md",
    },
    "neon": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#0C1517",
        "text": "#FFF1DC",
        "muted": "#C3D0CA",
        "accent": "#FFBE3D",
        "surface": "#1A282B",
        "border": "#5C7073",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/neon.md",
    },
    "bamboo": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#E6EBDD",
        "text": "#1D2F28",
        "muted": "#50625A",
        "accent": "#2F6B2C",
        "surface": "#D6DECB",
        "border": "#A9B79E",
        "latin": "Inter",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/bamboo.md",
    },
    "flock": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#FAE0BA",
        "text": "#222538",
        "muted": "#5B4152",
        "accent": "#A81E12",
        "surface": "#CBDADC",
        "border": "#BC8A85",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/flock.md",
    },
    "still": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#DDD8CD",
        "text": "#2B303A",
        "muted": "#4F4D4B",
        "accent": "#A0381F",
        "surface": "#EDE8DC",
        "border": "#C5BDAF",
        "latin": "Inter",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/still.md",
    },
    "pool": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#FBEEDB",
        "text": "#0B3350",
        "muted": "#3E5F74",
        "accent": "#C92A17",
        "surface": "#DFF2F0",
        "border": "#E5CDB6",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/pool.md",
    },
    "alpine": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F6E7C8",
        "text": "#16303F",
        "muted": "#3E5560",
        "accent": "#BB2D1A",
        "surface": "#FFF3DD",
        "border": "#9FA9B8",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/alpine.md",
    },
    "cake": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F3E7D3",
        "text": "#3F2018",
        "muted": "#6B4A3C",
        "accent": "#B3241F",
        "surface": "#FFF6E6",
        "border": "#C9D8C5",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/cake.md",
    },
    "matchstick": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#142A38",
        "text": "#F4E3BE",
        "muted": "#C9BFA6",
        "accent": "#F9B233",
        "surface": "#1D3A4B",
        "border": "#D9B878",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/matchstick.md",
    },
    "terrace": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F9E2B4",
        "text": "#23382F",
        "muted": "#4F6157",
        "accent": "#A63A1E",
        "surface": "#FBEBCB",
        "border": "#4B6B3E",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/terrace.md",
    },
    "fan": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#EDE0C6",
        "text": "#17404A",
        "muted": "#4C5F5E",
        "accent": "#B5321F",
        "surface": "#F7EDD6",
        "border": "#54230F",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/fan.md",
    },
    "deepsea": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#113D59",
        "text": "#FFFFFF",
        "muted": "#B9D6DC",
        "accent": "#FFD873",
        "surface": "#175473",
        "border": "#57B0BC",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/deepsea.md",
    },
    "bookshelf": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F3E8D0",
        "text": "#22382F",
        "muted": "#54635A",
        "accent": "#B23A26",
        "surface": "#FBF4E4",
        "border": "#C89663",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/bookshelf.md",
    },
    "umbrella": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#E3E9E8",
        "text": "#22313B",
        "muted": "#54646E",
        "accent": "#B5361F",
        "surface": "#F2F5F3",
        "border": "#9DAEB3",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/umbrella.md",
    },
    "chess": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F5E8CC",
        "text": "#33213A",
        "muted": "#66566B",
        "accent": "#B5371E",
        "surface": "#FFF3D8",
        "border": "#C9B383",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/chess.md",
    },
    "stamp": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#EADBBE",
        "text": "#1E3247",
        "muted": "#4A545E",
        "accent": "#AE321D",
        "surface": "#FBF4E3",
        "border": "#CDBB97",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/stamp.md",
    },
    "kite": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#CFE4E0",
        "text": "#1F3A50",
        "muted": "#435864",
        "accent": "#AE321D",
        "surface": "#F7F6EA",
        "border": "#9DBDB6",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/kite.md",
    },
    "vinyl": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F2DFBC",
        "text": "#4A231A",
        "muted": "#6E4A3A",
        "accent": "#A93620",
        "surface": "#FBF1DA",
        "border": "#C9A873",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/vinyl.md",
    },
    "flapboard": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#17191B",
        "text": "#F4ECDA",
        "muted": "#BDB6A6",
        "accent": "#F5B82E",
        "surface": "#2F3437",
        "border": "#4A5054",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/flapboard.md",
    },
    "tangram": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F4E9D4",
        "text": "#16305E",
        "muted": "#4F5D78",
        "accent": "#B5341D",
        "surface": "#FCF6E8",
        "border": "#C9BB9C",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/tangram.md",
    },
    "harbor": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F8E6C8",
        "text": "#17384A",
        "muted": "#4C626C",
        "accent": "#AE3620",
        "surface": "#FBF0DA",
        "border": "#D3BE97",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/harbor.md",
    },
    "lantern": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#1B2147",
        "text": "#FBE7C0",
        "muted": "#B9B6CF",
        "accent": "#F5B84C",
        "surface": "#232A58",
        "border": "#3A3F74",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/lantern.md",
    },
    "flask": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#E3EFE9",
        "text": "#16324A",
        "muted": "#4A6374",
        "accent": "#B23420",
        "surface": "#F6FBF8",
        "border": "#B7D0C9",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/flask.md",
    },
    "steamer": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#1F5B4C",
        "text": "#FBF1DC",
        "muted": "#CBD8C8",
        "accent": "#F2C24B",
        "surface": "#1A4F42",
        "border": "#38715F",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/steamer.md",
    },
    "cabinet": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#EFE3C8",
        "text": "#2F1B10",
        "muted": "#6A5240",
        "accent": "#A82A1C",
        "surface": "#F8F0DC",
        "border": "#CDB98F",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/cabinet.md",
    },
    "piano": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F8E3DA",
        "text": "#17161A",
        "muted": "#6B4F49",
        "accent": "#A32518",
        "surface": "#EFC6B7",
        "border": "#DDB2A3",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/piano.md",
    },
    "honeycomb": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#CFE7F1",
        "text": "#3B1F10",
        "muted": "#5E4333",
        "accent": "#B0175A",
        "surface": "#FBF0CF",
        "border": "#8FB6C5",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/honeycomb.md",
    },
    "ferris": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#43245A",
        "text": "#FCEBD0",
        "muted": "#D6C2E0",
        "accent": "#FF9550",
        "surface": "#532F69",
        "border": "#7C5489",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/ferris.md",
    },
    "gacha": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#DFF2E9",
        "text": "#173A36",
        "muted": "#48635D",
        "accent": "#5B2A96",
        "surface": "#BDE4D2",
        "border": "#A3D3BF",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/gacha.md",
    },
    "domino": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F6DFA0",
        "text": "#1E1A17",
        "muted": "#5E4A26",
        "accent": "#98190B",
        "surface": "#E9B83C",
        "border": "#D8B65F",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/domino.md",
    },
    "billiards": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#6E1730",
        "text": "#F7ECD6",
        "muted": "#E8C7BF",
        "accent": "#86CDEB",
        "surface": "#7E1E39",
        "border": "#A44562",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/billiards.md",
    },
    "lighthouse": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#FBF0D2",
        "text": "#22304A",
        "muted": "#5A5A68",
        "accent": "#B82D14",
        "surface": "#F5DFA6",
        "border": "#DCC592",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/lighthouse.md",
    },
    "zipper": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#305285",
        "text": "#FFF4DE",
        "muted": "#C9D6EA",
        "accent": "#FFBC3D",
        "surface": "#1D3357",
        "border": "#4F6EA6",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/zipper.md",
    },
    "pencil": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#E9ECEE",
        "text": "#23262E",
        "muted": "#4A515D",
        "accent": "#C42C16",
        "surface": "#FFFFFF",
        "border": "#B9C0C8",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/pencil.md",
    },
    "sushi": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#1B322B",
        "text": "#F6EEDC",
        "muted": "#CFC9B2",
        "accent": "#FF8F5E",
        "surface": "#11221D",
        "border": "#4C6B5D",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/sushi.md",
    },
    "hourglass": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F0B9A3",
        "text": "#3A1710",
        "muted": "#5E2F20",
        "accent": "#0B4F4E",
        "surface": "#F6CBB8",
        "border": "#7E3525",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/hourglass.md",
    },
    "archery": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#A9D34E",
        "text": "#12331C",
        "muted": "#234A24",
        "accent": "#98101A",
        "surface": "#C6E57A",
        "border": "#2B5218",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/archery.md",
    },
    "balloon": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#FDEBD2",
        "text": "#143C3E",
        "muted": "#2F5254",
        "accent": "#B52B15",
        "surface": "#FAD6B6",
        "border": "#0E5F5A",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/balloon.md",
    },
    "blocktower": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#B72E1E",
        "text": "#FFF4DC",
        "muted": "#FFE8CC",
        "accent": "#FFE14D",
        "surface": "#8A1E11",
        "border": "#F1CD8F",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/blocktower.md",
    },
    "dolls": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F7A9BC",
        "text": "#4A1028",
        "muted": "#6A1E3A",
        "accent": "#9C0F27",
        "surface": "#FFE6EA",
        "border": "#D9698A",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/dolls.md",
    },
    "knit": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F2B632",
        "text": "#1E2C55",
        "muted": "#3A2E10",
        "accent": "#9A100C",
        "surface": "#FFF3DC",
        "border": "#E9D7AE",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/knit.md",
    },
    "parking": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#555B6B",
        "text": "#FFFFFF",
        "muted": "#E6E8EE",
        "accent": "#FFCF3D",
        "surface": "#3F4554",
        "border": "#C9CCD1",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/parking.md",
    },
    "ice": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#D3C5F5",
        "text": "#33205C",
        "muted": "#4A3A78",
        "accent": "#A6123A",
        "surface": "#F1ECFD",
        "border": "#A78FE0",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/ice.md",
    },
    "toothpaste": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#8FDDDB",
        "text": "#10294A",
        "muted": "#23466A",
        "accent": "#A50F1B",
        "surface": "#E6F7F5",
        "border": "#A9C9CB",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/toothpaste.md",
    },
    "abacus": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#0F6152",
        "text": "#FFF4DC",
        "muted": "#D9E3CF",
        "accent": "#FFD054",
        "surface": "#0A4237",
        "border": "#F0D29B",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/abacus.md",
    },
    "bowling": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#1B2470",
        "text": "#FFFFFF",
        "muted": "#C9D3FF",
        "accent": "#FFD84D",
        "surface": "#121846",
        "border": "#7893D8",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/bowling.md",
    },
    "laundry": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#A9DDF6",
        "text": "#17325C",
        "muted": "#35507A",
        "accent": "#B0122A",
        "surface": "#E9F6FD",
        "border": "#8DB4CC",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/laundry.md",
    },
    "suitcase": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F79A52",
        "text": "#1A2C50",
        "muted": "#26325A",
        "accent": "#7A1206",
        "surface": "#FFE3C4",
        "border": "#FFD9AE",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/suitcase.md",
    },
    "eggs": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#FFD84F",
        "text": "#4A2408",
        "muted": "#6B3D14",
        "accent": "#A8180F",
        "surface": "#FFF1BF",
        "border": "#E0A92E",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/eggs.md",
    },
    "elevator": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#701845",
        "text": "#FFF3DC",
        "muted": "#F3CDBB",
        "accent": "#FFCB57",
        "surface": "#4F0E30",
        "border": "#9A4468",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/elevator.md",
    },
    "jigsaw": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#2457C5",
        "text": "#FFFFFF",
        "muted": "#D6E2FF",
        "accent": "#FFDD66",
        "surface": "#173E96",
        "border": "#6F97EA",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/jigsaw.md",
    },
    "train": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#FFE6BF",
        "text": "#26324F",
        "muted": "#6B4326",
        "accent": "#A81E2A",
        "surface": "#FFD59A",
        "border": "#BF9C78",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/train.md",
    },
    "bucket": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#0A6570",
        "text": "#FFFFFF",
        "muted": "#D3EEF0",
        "accent": "#FFD65C",
        "surface": "#064750",
        "border": "#4E9AA2",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/bucket.md",
    },
    "keys": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#B5172F",
        "text": "#FFFFFF",
        "muted": "#FFD9D2",
        "accent": "#FFD65C",
        "surface": "#8E1224",
        "border": "#FFCFC8",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/keys.md",
    },
    "plug": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#2B1D63",
        "text": "#FFFFFF",
        "muted": "#D8CFF5",
        "accent": "#FFD766",
        "surface": "#1B1240",
        "border": "#6A5AB0",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/plug.md",
    },
    "giraffe": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#FF8FA6",
        "text": "#4A1326",
        "muted": "#6B2338",
        "accent": "#17347F",
        "surface": "#FFB3C0",
        "border": "#5B2333",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/giraffe.md",
    },
    "snowball": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#C6E2F6",
        "text": "#16294A",
        "muted": "#2C4A6E",
        "accent": "#C01A36",
        "surface": "#E2F0FA",
        "border": "#3F6488",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/snowball.md",
    },
    "piggy": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#8FDCC2",
        "text": "#0F3B34",
        "muted": "#1A5042",
        "accent": "#A3123F",
        "surface": "#C4EFE0",
        "border": "#1C6052",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/piggy.md",
    },
    "lights": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#22335C",
        "text": "#FFFFFF",
        "muted": "#C9D4EE",
        "accent": "#5DF0A0",
        "surface": "#17233F",
        "border": "#93A4D0",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/lights.md",
    },
    "octopus": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#0D6D80",
        "text": "#FFFFFF",
        "muted": "#E3F7F9",
        "accent": "#FFE76B",
        "surface": "#0A4F60",
        "border": "#C6EAEF",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/octopus.md",
    },
    "magnet": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#FFC636",
        "text": "#3B1D08",
        "muted": "#5E3312",
        "accent": "#9E0F26",
        "surface": "#FFE08A",
        "border": "#7A4A12",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/magnet.md",
    },
    "snail": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#C8B4F3",
        "text": "#2E1A4A",
        "muted": "#46326E",
        "accent": "#8F0F31",
        "surface": "#E4DAFB",
        "border": "#574088",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/snail.md",
    },
    "chameleon": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#FFF0DC",
        "text": "#2B1B45",
        "muted": "#5B4A72",
        "accent": "#A81C1C",
        "surface": "#FFDDB3",
        "border": "#6E5C86",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/chameleon.md",
    },
    "ants": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#FFB184",
        "text": "#3F1020",
        "muted": "#5E2A32",
        "accent": "#860C1C",
        "surface": "#FFD5B8",
        "border": "#7E3B3B",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/ants.md",
    },
    "owl": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#143F37",
        "text": "#FFFFFF",
        "muted": "#BFE0D6",
        "accent": "#FFD765",
        "surface": "#1C5247",
        "border": "#7DB5A7",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/owl.md",
    },
    "coffee": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#5F3224",
        "text": "#FFF6E6",
        "muted": "#EBCBB0",
        "accent": "#FFC98A",
        "surface": "#744232",
        "border": "#CDA086",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/coffee.md",
    },
    "kangaroo": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#226643",
        "text": "#FFFFFF",
        "muted": "#D3EBD9",
        "accent": "#FFE36E",
        "surface": "#1B5236",
        "border": "#B9E1C7",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/kangaroo.md",
    },
    "parachute": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#FFA08C",
        "text": "#35123A",
        "muted": "#5A2246",
        "accent": "#7A0B2B",
        "surface": "#FFC9BA",
        "border": "#7A2E48",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/parachute.md",
    },
    "torn": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#FFC61A",
        "text": "#17130F",
        "muted": "#5A3A08",
        "accent": "#A3180A",
        "surface": "#FFE39A",
        "border": "#7A4E0C",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/torn.md",
    },
    "opart": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#FEFEFE",
        "text": "#0B0B0D",
        "muted": "#474752",
        "accent": "#2B1BFF",
        "surface": "#ECECF2",
        "border": "#666674",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/opart.md",
    },
    "thermal": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#150A38",
        "text": "#FFFFFF",
        "muted": "#CFC4F2",
        "accent": "#FFC637",
        "surface": "#24105A",
        "border": "#A493D8",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/thermal.md",
    },
    "pointillist": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#FFF6E3",
        "text": "#14265C",
        "muted": "#46507A",
        "accent": "#B3172E",
        "surface": "#FBE6C4",
        "border": "#7A6A58",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/pointillist.md",
    },
    "scanner": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F4F7F1",
        "text": "#10264F",
        "muted": "#45587A",
        "accent": "#C01E26",
        "surface": "#FFE9CF",
        "border": "#5E6F8C",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/scanner.md",
    },
    "receipt": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#006B47",
        "text": "#FFFEFA",
        "muted": "#CDEBDD",
        "accent": "#FFDE59",
        "surface": "#005A3B",
        "border": "#BCE5D2",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/receipt.md",
    },
    "lightroom": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#FFC9AE",
        "text": "#4B0A2C",
        "muted": "#6E2440",
        "accent": "#9C0F3C",
        "surface": "#FFE7D9",
        "border": "#8C3A54",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/lightroom.md",
    },
    "constructivist": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#EFE5D0",
        "text": "#16120E",
        "muted": "#4F463A",
        "accent": "#A8140F",
        "surface": "#FBF5E6",
        "border": "#6E6252",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/constructivist.md",
    },
    "memphis": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#FFA9C6",
        "text": "#15121A",
        "muted": "#4A1730",
        "accent": "#3B1E9E",
        "surface": "#FFE0EB",
        "border": "#7D274B",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/memphis.md",
    },
    "dotlink": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#FDFEFF",
        "text": "#14161F",
        "muted": "#4A5068",
        "accent": "#1F3DFF",
        "surface": "#EDF1FF",
        "border": "#5F6A8C",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/dotlink.md",
    },
    "maze": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#FFCB05",
        "text": "#17130F",
        "muted": "#4F3B00",
        "accent": "#A00F0A",
        "surface": "#FFE58A",
        "border": "#6A4F00",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/maze.md",
    },
    "origami": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#E8ECE7",
        "text": "#1E2A33",
        "muted": "#46545C",
        "accent": "#B8231A",
        "surface": "#FBFCF9",
        "border": "#56656A",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/origami.md",
    },
    "impossible": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F6C9B4",
        "text": "#1D2B5E",
        "muted": "#4A3A5E",
        "accent": "#9E2214",
        "surface": "#FFF4E2",
        "border": "#774A4E",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/impossible.md",
    },
    "kaleido": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#2A1050",
        "text": "#FFF3DC",
        "muted": "#D6C6F0",
        "accent": "#FFC23C",
        "surface": "#3D1D6B",
        "border": "#A48BD0",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/kaleido.md",
    },
    "popups": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#00716A",
        "text": "#FFFFFF",
        "muted": "#E6F5F2",
        "accent": "#FFF27A",
        "surface": "#005A54",
        "border": "#CFEFEA",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/popups.md",
    },
    "doubleexp": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F8E3D3",
        "text": "#17313A",
        "muted": "#4A5A60",
        "accent": "#A63A0C",
        "surface": "#FFF6DF",
        "border": "#6C6059",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/doubleexp.md",
    },
    "clippings": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#B3121D",
        "text": "#FFFAEE",
        "muted": "#FFD9D2",
        "accent": "#FFE14D",
        "surface": "#8E0D16",
        "border": "#FFCBC4",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/clippings.md",
    },
    "exploded": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#BFE5DA",
        "text": "#16302B",
        "muted": "#35534C",
        "accent": "#A8231A",
        "surface": "#EAF7F2",
        "border": "#44655C",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/exploded.md",
    },
    "blackout": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F4F1E8",
        "text": "#15130F",
        "muted": "#55514A",
        "accent": "#C2210F",
        "surface": "#FFFFFF",
        "border": "#6C675F",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/blackout.md",
    },
    "clueboard": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#EAC48F",
        "text": "#1E1A17",
        "muted": "#4E3D2A",
        "accent": "#9C0F1A",
        "surface": "#FBF2DE",
        "border": "#684B26",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/clueboard.md",
    },
    "tarot": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#171A45",
        "text": "#FFF3D6",
        "muted": "#CFCBEA",
        "accent": "#FFCB57",
        "surface": "#22265C",
        "border": "#9DA0DC",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/tarot.md",
    },
    "scratch": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#121014",
        "text": "#FFFFFF",
        "muted": "#CFCBD6",
        "accent": "#FFC02E",
        "surface": "#221D28",
        "border": "#958DA4",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/scratch.md",
    },
    "pipes": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#FFCF33",
        "text": "#17202B",
        "muted": "#4A4020",
        "accent": "#A81C0E",
        "surface": "#FFF8E4",
        "border": "#685308",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/pipes.md",
    },
    "amphora": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F29B5E",
        "text": "#17110E",
        "muted": "#4A2A18",
        "accent": "#80120A",
        "surface": "#FBE0C0",
        "border": "#5F3217",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/amphora.md",
    },
    "opera": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F6EAD3",
        "text": "#17120F",
        "muted": "#57493B",
        "accent": "#A8121C",
        "surface": "#FFFBF2",
        "border": "#7A5F45",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/opera.md",
    },
    "treering": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#163A2E",
        "text": "#F6E4BF",
        "muted": "#CBD6B8",
        "accent": "#FF9F78",
        "surface": "#1F4B3C",
        "border": "#C9B88F",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/treering.md",
    },
    "coaster": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#A6E1F6",
        "text": "#1B2440",
        "muted": "#31466A",
        "accent": "#AE1119",
        "surface": "#FFFFFF",
        "border": "#3A5C7C",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/coaster.md",
    },
    "butterflies": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F1E8D5",
        "text": "#1E1A17",
        "muted": "#57493B",
        "accent": "#A3261A",
        "surface": "#FFFDF6",
        "border": "#755638",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/butterflies.md",
    },
    "rocket": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#FF9A52",
        "text": "#2A1A3E",
        "muted": "#4A2C46",
        "accent": "#820D2B",
        "surface": "#FFF1D6",
        "border": "#6B3038",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/rocket.md",
    },
    "disco": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#2B0F54",
        "text": "#FFF6FF",
        "muted": "#D6C8F0",
        "accent": "#FFD84A",
        "surface": "#3B1D70",
        "border": "#BBA6E6",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/disco.md",
    },
    "zengarden": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#EAE2D2",
        "text": "#2B2A28",
        "muted": "#57503F",
        "accent": "#A32B1E",
        "surface": "#F8F3E8",
        "border": "#6A5F48",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/zengarden.md",
    },
    "radarscope": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#07130F",
        "text": "#E9FFF3",
        "muted": "#A9D6C0",
        "accent": "#FFB02E",
        "surface": "#0F2A20",
        "border": "#6B9482",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/radarscope.md",
    },
    "blackboard": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#1F5145",
        "text": "#F4F1E4",
        "muted": "#CFE0D2",
        "accent": "#FFD966",
        "surface": "#2A6556",
        "border": "#A9C7B6",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/blackboard.md",
    },
    "stickies": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#DCE6EA",
        "text": "#1E2A3A",
        "muted": "#435266",
        "accent": "#C01F49",
        "surface": "#FFFFFF",
        "border": "#4F6473",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/stickies.md",
    },
    "fossil": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#7A2C22",
        "text": "#FFF4DD",
        "muted": "#F0CDB4",
        "accent": "#FFC24A",
        "surface": "#8F3B2F",
        "border": "#E5B99B",
        "latin": "Source Serif 4",
        "cjk": "Noto Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/fossil.md",
    },
    "mahjong": {
        "visual_style": "vintage-poster",
        "mode": "narrative",
        "bg": "#F6B8A0",
        "text": "#26221F",
        "muted": "#5B3A30",
        "accent": "#A3131F",
        "surface": "#FFF9EA",
        "border": "#783B2D",
        "latin": "Inter",
        "cjk": "Noto Sans SC",
        "motion": "claude",
        "dna_doc": "references/styles/mahjong.md",
    },
    "ink-space": {
        "visual_style": "ink-notes",
        "mode": "narrative",
        "bg": "#F1ECE1",
        "text": "#1D1C1A",
        "muted": "#5F5A51",
        "accent": "#A5322A",
        "surface": "#E6DFD1",
        "border": "#C2BCB0",
        "latin": "Source Serif 4",
        "cjk": "LXGW WenKai Lite",
        "motion": "claude",
        "dna_doc": "references/styles/ink-space.md",
    },
    "keynote-apple": {
        "visual_style": "photo-editorial",
        "mode": "showcase",
        "bg": "#F5F5F7",
        "text": "#1D1D1F",
        "muted": "#5C5C61",
        "accent": "#0066CC",
        "surface": "#FFFFFF",
        "border": "#D2D2D7",
        "latin": "Inter Display",
        "cjk": "Source Han Sans SC",
        "motion": "apple",
        "dna_doc": "references/styles/keynote-apple.md",
    },
    "editorial-magazine": {
        "visual_style": "editorial",
        "mode": "narrative",
        "bg": "#F5F0E6",
        "text": "#1B1917",
        "muted": "#5F584F",
        "accent": "#A63D2F",
        "surface": "#EDE5D6",
        "border": "#C9BFA9",
        "latin": "Source Serif 4",
        "cjk": "Source Han Serif SC",
        "motion": "claude",
        "dna_doc": "references/styles/editorial-magazine.md",
    },
    "swiss-data": {
        "visual_style": "data-journalism",
        "mode": "pyramid",
        "bg": "#FFFFFF",
        "text": "#0F0F10",
        "muted": "#52525B",
        "accent": "#D92B2B",
        "surface": "#F4F4F5",
        "border": "#D4D4D8",
        "latin": "Inter",
        "cjk": "Source Han Sans SC",
        "motion": "material",
        "dna_doc": "references/styles/swiss-data.md",
    },
    "cn-launch-stage": {
        "visual_style": "dark-tech",
        "mode": "showcase",
        "bg": "#07090F",
        "text": "#F8FAFC",
        "muted": "#94A3B8",
        "accent": "#22D3EE",
        "surface": "#101624",
        "border": "#1E293B",
        "latin": "Inter Display",
        "cjk": "Source Han Sans SC",
        "motion": "apple",
        "dna_doc": "references/styles/cn-launch-stage.md",
    },
}

EXPECTED_LEGACY = {
    "swiss-minimal": {
        "visual_style": "swiss-minimal",
        "mode": "pyramid",
        "bg": "#FAFAF7",
        "text": "#111111",
        "muted": "#575753",
        "accent": "#E4572E",
        "surface": "#FFFFFF",
        "border": "#E2E2DC",
        "latin": "Segoe UI",
        "cjk": "Microsoft YaHei",
        "motion": "apple",
    },
    "warm-editorial": {
        "visual_style": "editorial",
        "mode": "narrative",
        "bg": "#F6F1EA",
        "text": "#1E1B18",
        "muted": "#635B54",
        "accent": "#B84A27",
        "surface": "#FFFDF9",
        "border": "#DFD7CC",
        "latin": "Georgia",
        "cjk": "SimSun",
        "motion": "claude",
    },
    "dark-tech": {
        "visual_style": "dark-tech",
        "mode": "showcase",
        "bg": "#0B0F17",
        "text": "#F1F5F9",
        "muted": "#94A3B8",
        "accent": "#38BDF8",
        "surface": "#151C2C",
        "border": "#263248",
        "latin": "Segoe UI",
        "cjk": "Microsoft YaHei",
        "motion": "apple",
    },
    "soft-modern": {
        "visual_style": "soft-rounded",
        "mode": "instructional",
        "bg": "#F8FAFC",
        "text": "#0F172A",
        "muted": "#526075",
        "accent": "#4F46E5",
        "surface": "#FFFFFF",
        "border": "#E2E8F0",
        "latin": "Calibri",
        "cjk": "Microsoft YaHei",
        "motion": "material",
    },
    "photo-magazine": {
        "visual_style": "photo-editorial",
        "mode": "showcase",
        "bg": "#121212",
        "text": "#FAFAFA",
        "muted": "#A3A3A3",
        "accent": "#F59E0B",
        "surface": "#1E1E1E",
        "border": "#333333",
        "latin": "Trebuchet MS",
        "cjk": "Microsoft YaHei",
        "motion": "apple",
    },
    "academic-clarity": {
        "visual_style": "data-journalism",
        "mode": "pyramid",
        "bg": "#FFFFFF",
        "text": "#1A202C",
        "muted": "#5A6577",
        "accent": "#1D4ED8",
        "surface": "#F8FAFC",
        "border": "#CBD5E1",
        "latin": "Cambria",
        "cjk": "SimSun",
        "motion": "claude",
    },
    "keynote-launch": {
        "visual_style": "glassmorphism",
        "mode": "showcase",
        "bg": "#09090B",
        "text": "#FAFAFA",
        "muted": "#A1A1AA",
        "accent": "#A855F7",
        "surface": "#18181B",
        "border": "#27272A",
        "latin": "Segoe UI",
        "cjk": "Microsoft YaHei",
        "motion": "apple",
    },
    "warm-humanist": {
        "visual_style": "ink-notes",
        "mode": "narrative",
        "bg": "#FAF6F0",
        "text": "#292524",
        "muted": "#68605B",
        "accent": "#C26D4A",
        "surface": "#FFFFFF",
        "border": "#E7DFD5",
        "latin": "Cambria",
        "cjk": "KaiTi",
        "motion": "claude",
    },
}

BRIEF = {
    "title": "让复杂的工作变简单",
    "purpose": "product-launch",
    "audience": "外部客户，非技术",
    "duration_min": 15,
    "slide_count": {"min": 8, "max": 12},
    "tone": "沉稳、有信心",
    "must_keep": ["90 分钟", "客户案例 A"],
    "brand": {"colors": ["#0A0A0A"], "fonts": [], "logo": None},
    "delivery": {"mode": "presenter", "software": "PowerPoint 365"},
    "language": "zh-CN",
}

OUTLINE = """# 让复杂的工作变简单

> 用更少的切换，把每次会议都带回决策。
> 用途：产品发布 ｜ 观众：外部客户 ｜ 时长：15 分钟 ｜ 目标页数：8–12
> 叙事框架：问题—洞察—方案—证据—行动 ｜ 语言：zh-CN

## 01 封面｜anchor

- 角色：cover
- 版式原型：cover-hero
- 核心观点：让会议回到决策
- 屏幕文字：
  - 标题：让复杂的工作变简单

## 02 问题｜dense

- 角色：content
- 版式原型：big-kpi
- 核心观点：每天 90 分钟浪费在切换工具

## 03 方案｜breathing

- 角色：content
- 版式原型：three-cards
- 核心观点：所有工作在一个入口完成

## 04 证据｜breathing

- 角色：content
- 版式原型：case-metric
- 核心观点：客户 30 天节省 12 小时
"""

CUSTOM_STYLE = {
    "name": "测试自定义风格",
    "description": "用于验证自定义 style JSON 路径",
    "preset": "custom-test",
    "engine": {"visual_style": "soft-rounded", "mode": "instructional"},
    "palette": {
        "bg": "#f8fafc",
        "text": "#0f172a",
        "muted": "#526075",
        "accent": "#4f46e5",
        "surface": "#ffffff",
        "border": "#e2e8f0",
    },
    "type": {
        "latin": "Calibri",
        "cjk": "Microsoft YaHei",
        "scale": 1.3,
        "body_px": 24,
    },
    "shape_language": "圆角卡片",
    "image_direction": "明亮产品截图",
    "motion_language": "material",
    "reference_images": [],
}


def write_json(path: Path, data) -> Path:
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return path


def build_deck(base: Path) -> Path:
    deck = base / "sample-deck"
    deck.mkdir(parents=True, exist_ok=True)
    write_json(deck / "brief.json", BRIEF)
    (deck / "outline.md").write_text(OUTLINE, encoding="utf-8")
    return deck


def run_cli(*arguments: str) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run(
        [sys.executable, "-B", str(SAMPLES_SCRIPT), *arguments],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        check=False,
    )


@pytest.mark.parametrize("name", ALL_PRESET_NAMES)
def test_preset_files_exist_and_validate_cleanly(name: str):
    path = PRESET_DIR / f"{name}.json"
    assert path.is_file(), name
    result = validate_file(path, "style")
    assert result.ok is True, result.errors
    assert result.errors == []
    assert result.warnings == []


@pytest.mark.parametrize("name", FLAGSHIP_NAMES)
def test_flagship_preset_contract_and_dna_fields(name: str):
    data = json.loads((PRESET_DIR / f"{name}.json").read_text(encoding="utf-8"))
    expected = EXPECTED_FLAGSHIP[name]
    assert data["preset"] == name
    assert data["tier"] == "flagship"
    assert data["dna_doc"] == expected["dna_doc"]
    assert (SKILL_DIR / data["dna_doc"]).is_file()
    assert data["engine"]["visual_style"] == expected["visual_style"]
    assert data["engine"]["mode"] == expected["mode"]
    for key in ("bg", "text", "muted", "accent", "surface", "border"):
        assert data["palette"][key] == expected[key]
    assert data["type"]["latin"] == expected["latin"]
    assert data["type"]["cjk"] == expected["cjk"]
    assert data["type"]["body_px"] >= 22
    assert data["motion_language"] == expected["motion"]
    assert data["reference_images"] == []

    # Grid & role hierarchy
    grid = data["grid"]
    assert grid["columns"] == {"modular": 9}.get(name, 12)  # its page is 9 square cells wide
    assert grid["margin_x"] > 0 and grid["margin_y"] > 0 and grid["gutter"] > 0
    roles = data["type"]["roles"]
    assert set(roles.keys()) == {"display", "heading", "body", "numeric", "caption"}
    assert roles["body"]["size_px"] >= 22
    assert roles["caption"]["size_px"] >= 16
    assert roles["display"]["size_px"] > roles["heading"]["size_px"] > roles["body"]["size_px"]
    assert len(data["signature_moves"]) >= 5
    assert len(data["forbidden"]) >= 4
    assert len(data["image_direction"]) >= 120


@pytest.mark.parametrize("name", FLAGSHIP_NAMES)
def test_flagship_dna_docs_contain_measurable_sections(name: str):
    doc_path = STYLES_DNA_DIR / f"{name}.md"
    assert doc_path.is_file(), doc_path
    text = doc_path.read_text(encoding="utf-8")
    assert "1280" in text and "720" in text
    for role in ("display", "heading", "body", "numeric", "caption"):
        assert role in text
    assert "image_pipeline.py" in text
    assert "archetypes.md" in text
    # At least 5 signature moves with coordinate sketches
    moves = re.findall(r"^###\s+母题\s*[1-9]", text, flags=re.MULTILINE)
    assert len(moves) >= 5, f"{name} has only {len(moves)} signature moves"
    assert "禁用" in text and "Forbidden" in text
    assert "图表" in text
    assert "动效" in text


@pytest.mark.parametrize("name", LEGACY_NAMES)
def test_legacy_preset_matches_curated_contract(name: str):
    data = json.loads((PRESET_DIR / f"{name}.json").read_text(encoding="utf-8"))
    expected = EXPECTED_LEGACY[name]
    assert data["preset"] == name
    assert data["tier"] == "legacy"
    assert data["engine"]["visual_style"] == expected["visual_style"]
    assert data["engine"]["mode"] == expected["mode"]
    for key in ("bg", "text", "muted", "accent", "surface", "border"):
        assert data["palette"][key] == expected[key]
    assert data["type"]["latin"] == expected["latin"]
    assert data["type"]["cjk"] == expected["cjk"]
    assert data["motion_language"] == expected["motion"]
    assert data["reference_images"] == []
    assert 1.1 <= data["type"]["scale"] <= 1.8
    assert 14 <= data["type"]["body_px"] <= 36


def test_preset_readme_documents_flagship_legacy_and_extraction_rules():
    readme = (PRESET_DIR / "README.md").read_text(encoding="utf-8")
    assert "参考图提取规范" in readme
    assert "text" in readme and "4.5:1" in readme
    assert "tier: \"flagship\"" in readme
    assert "tier: \"legacy\"" in readme
    for name in ALL_PRESET_NAMES:
        assert f"{name}.json" in readme


def test_list_presets_and_load_preset():
    names = style_samples.list_presets()
    assert tuple(names) == ALL_PRESET_NAMES
    flagship = style_samples.load_preset("keynote-apple")
    assert flagship["preset"] == "keynote-apple"
    assert flagship["tier"] == "flagship"
    legacy = style_samples.load_preset("swiss-minimal")
    assert legacy["preset"] == "swiss-minimal"
    assert legacy["tier"] == "legacy"
    assert style_samples.load_preset(PRESET_DIR / "dark-tech.json")["preset"] == "dark-tech"
    with pytest.raises(style_samples.StyleSampleError):
        style_samples.load_preset("does-not-exist")


def test_list_presets_cli():
    result = run_cli("--list-presets")
    assert result.returncode == 0, result.stderr
    for name in ALL_PRESET_NAMES:
        assert name in result.stdout
    payload = json.loads(run_cli("--list-presets", "--json").stdout)
    assert payload["ok"] is True
    assert [item["name"] for item in payload["presets"]] == list(ALL_PRESET_NAMES)
    tiers = {item["name"]: item["tier"] for item in payload["presets"]}
    for name in FLAGSHIP_NAMES:
        assert tiers[name] == "flagship"
    for name in LEGACY_NAMES:
        assert tiers[name] == "legacy"


def test_generate_samples_defaults_to_flagship_triplet_and_passes_engine(tmp_path):
    deck = build_deck(tmp_path)
    result = style_samples.generate_style_samples(deck)

    assert result["ok"] is True
    assert len(result["candidates"]) == 3
    # M12.4: with a brief present, the default candidates are the content-ranked top 3
    # (a product-launch brief puts the launch stage first).
    import style_recommend

    expected = [item.preset for item in style_recommend.recommend_for_deck(deck)[:3]]
    assert [c["slug"] for c in result["candidates"]] == expected
    assert expected[0] == "cn-launch-stage"
    assert result["candidates"][0]["recommendation"]["rank"] == 1
    assert result["sample"]["title"] == "让复杂的工作变简单"
    assert result["sample"]["subtitle"] == "用更少的切换，把每次会议都带回决策。"
    assert result["sample"]["kicker"] == "产品发布"
    assert result["sample"]["points"] == [
        "让会议回到决策",
        "每天 90 分钟浪费在切换工具",
        "所有工作在一个入口完成",
    ]

    index = deck / "style_samples" / "index.html"
    html = index.read_text(encoding="utf-8")
    # 3 flagship candidates × 3 slides each = 9 embedded SVGs
    assert html.count("<svg") == 9
    for candidate in result["candidates"]:
        assert candidate["tier"] == "flagship"
        assert candidate["slug"] in html
        assert candidate["preset"] in html
        assert len(candidate["slides"]) == 3
        assert [s["file"] for s in candidate["slides"]] == [
            "01_cover.svg",
            "02_data.svg",
            "03_media.svg",
        ]
        for slide in candidate["slides"]:
            svg_path = Path(slide["path"])
            assert svg_path.is_file()
            svg = svg_path.read_text(encoding="utf-8")
            assert 'viewBox="0 0 1280 720"' in svg
            assert '<rect id="bg" data-pptx-role="background"' in svg
            assert 'data-pptx-bounds="' in svg
            for color in re.findall(r"#[0-9A-Fa-f]{6}", svg):
                assert color == color.upper(), f"lowercase hex color: {color}"
        candidate_dir = Path(candidate["cover"]).parents[1]
        quality = engine.quality_check(candidate_dir, stage="final")
        assert quality["ok"], quality["stdout"] + quality["stderr"]

    apple_ratio = wcag_contrast_ratio("#1D1D1F", "#F5F5F7")
    assert f"{apple_ratio:.2f}:1" in html
    assert "WCAG Contrast" in html
    assert "Typography Scale" in html
    assert "visual_style" in html
    assert "motion_language" in html
    assert "Forbidden" in html
    assert "--select" in html


def test_all_flagship_samples_pass_quality_and_forbidden_smoke_checks(tmp_path):
    deck = build_deck(tmp_path)
    result = style_samples.generate_style_samples(
        deck,
        candidates=FLAGSHIP_NAMES,
    )
    assert result["ok"] is True
    assert len(result["candidates"]) == len(FLAGSHIP_NAMES)

    index_html = (deck / "style_samples" / "index.html").read_text(encoding="utf-8")
    assert index_html.count("<svg") == 3 * len(FLAGSHIP_NAMES)
    assert "board-four" in index_html

    bg_colors: set[str] = set()
    for candidate in result["candidates"]:
        slug = candidate["slug"]
        bg_colors.add(candidate["style"]["palette"]["bg"])
        candidate_dir = Path(candidate["cover"]).parents[1]
        quality = engine.quality_check(candidate_dir, stage="final")
        assert quality["ok"], f"{slug} failed quality_check:\n{quality['stdout']}\n{quality['stderr']}"

        for slide in candidate["slides"]:
            svg_text = Path(slide["path"]).read_text(encoding="utf-8")
            # No SVG blur/drop-shadow filter hacks
            # paperlight alone may use its two paper shadows, which export as native ones
            made = set(re.findall(r'<filter id="([^"]+)"', svg_text))
            assert made <= ({"paper", "paper-small"} if slug == "paperlight" else set())
            assert svg_text.count("feDropShadow") == len(made)
            assert "feGaussianBlur" not in svg_text

            root = ET.fromstring(svg_text)
            # Every text element in flagship samples must be >= 16px
            for elem in root.iter():
                tag = elem.tag.split("}")[-1]
                if tag == "text":
                    size_attr = elem.attrib.get("font-size")
                    if size_attr is not None:
                        assert float(size_attr) >= 16.0, (
                            f"{slug}/{slide['file']} text below 16px: {size_attr}"
                        )
                    family = elem.attrib.get("font-family", "")
                    if "Source Serif 4" in family:
                        assert "'Source Serif 4'" in family, (
                            "font family containing digits must be CSS-quoted"
                        )

            # Forbidden-pattern smoke checks on non-decoration content groups
            for g in root.findall(".//{http://www.w3.org/2000/svg}g"):
                role = g.attrib.get("data-pptx-role", "")
                if role == "decoration":
                    continue
                rects = g.findall("{http://www.w3.org/2000/svg}rect")
                for rect in rects:
                    rx_val = float(rect.attrib.get("rx", "0") or 0)
                    # No SaaS pill tags (rx >= 12) or rounded cards in content groups
                    assert rx_val < 12, (
                        f"{slug}/{slide['file']} group {g.attrib.get('id')} has pill/card rx={rx_val}"
                    )
                    if slug in ("swiss-data", "editorial-magazine"):
                        assert rx_val == 0, (
                            f"{slug}/{slide['file']} must use sharp rx=0 corners, got rx={rx_val}"
                        )
                # No nested card containers (two large bordered rects in one content group)
                bordered_boxes = [
                    r for r in rects
                    if r.attrib.get("stroke")
                    and float(r.attrib.get("width", "0")) >= 120
                    and float(r.attrib.get("height", "0")) >= 80
                ]
                assert len(bordered_boxes) == 0, (
                    f"{slug}/{slide['file']} group {g.attrib.get('id')} uses SaaS card box"
                )

    # All flagship styles must have distinct canvas backgrounds
    assert len(bg_colors) == len(FLAGSHIP_NAMES)


def test_cli_generates_and_selects_valid_flagship_and_legacy_style(tmp_path):
    # Flagship CLI select
    flagship_deck = build_deck(tmp_path / "flagship")
    flagship_deck_result = run_cli(
        str(flagship_deck),
        "--presets",
        "keynote-apple,editorial-magazine,cn-launch-stage",
        "--select",
        "3",
        "--json",
    )
    assert flagship_deck_result.returncode == 0, flagship_deck_result.stderr
    f_payload = json.loads(flagship_deck_result.stdout)
    assert f_payload["ok"] is True
    assert f_payload["selection"]["slug"] == "cn-launch-stage"
    f_style = json.loads((flagship_deck / "style.json").read_text(encoding="utf-8"))
    assert f_style["preset"] == "cn-launch-stage"
    assert f_style["tier"] == "flagship"
    f_validation = validate_file(flagship_deck / "style.json", "style")
    assert f_validation.ok is True and f_validation.warnings == []

    # Legacy CLI select still works with 2 slides per candidate
    legacy_root = tmp_path / "legacy"
    legacy_root.mkdir()
    deck = build_deck(legacy_root)
    result = run_cli(
        str(deck),
        "--presets",
        "swiss-minimal,warm-editorial,dark-tech",
        "--select",
        "2",
        "--json",
    )
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["ok"] is True
    assert len(payload["candidates"]) == 3
    assert all(len(c["slides"]) == 2 for c in payload["candidates"])
    assert payload["selection"]["slug"] == "warm-editorial"
    style_path = deck / "style.json"
    assert style_path.is_file()
    validation = validate_file(style_path, "style")
    assert validation.ok is True
    assert validation.errors == []
    assert validation.warnings == []
    style = json.loads(style_path.read_text(encoding="utf-8"))
    assert style["preset"] == "warm-editorial"
    assert style["engine"]["visual_style"] == "editorial"
    html = (deck / "style_samples" / "index.html").read_text(encoding="utf-8")
    assert html.count("<svg") == 6
    assert "SELECTED" in html


def test_select_after_generation_without_regenerating(tmp_path):
    deck = build_deck(tmp_path)
    first = style_samples.generate_style_samples(deck)
    assert first["ok"] is True
    result = run_cli(str(deck), "--select", "swiss-data", "--json")
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["selection"]["slug"] == "swiss-data"
    style = json.loads((deck / "style.json").read_text(encoding="utf-8"))
    assert style["preset"] == "swiss-data"
    assert style["tier"] == "flagship"
    assert (deck / "style_samples" / "keynote-apple" / "svg_output" / "01_cover.svg").is_file()
    assert (deck / "style_samples" / "keynote-apple" / "svg_output" / "02_data.svg").is_file()
    assert (deck / "style_samples" / "keynote-apple" / "svg_output" / "03_media.svg").is_file()


def test_custom_style_path_candidate(tmp_path):
    deck = build_deck(tmp_path)
    custom_path = write_json(tmp_path / "my-style.json", CUSTOM_STYLE)
    result = style_samples.generate_style_samples(
        deck,
        candidates=[custom_path, "dark-tech"],
    )
    assert result["ok"] is True
    slugs = [candidate["slug"] for candidate in result["candidates"]]
    assert slugs == ["custom-test", "dark-tech"]
    custom_svg = Path(result["candidates"][0]["cover"]).read_text(encoding="utf-8")
    assert 'font-family="Calibri, Microsoft YaHei"' in custom_svg
    selection = style_samples.select_style(deck, "custom-test")
    assert selection["ok"] is True
    style = json.loads((deck / "style.json").read_text(encoding="utf-8"))
    assert style["palette"]["bg"] == "#F8FAFC"


def test_generation_accepts_english_brief_and_override_points(tmp_path):
    deck = tmp_path / "english-deck"
    deck.mkdir()
    brief = dict(BRIEF)
    brief.update(
        {
            "title": "A clearer way to decide",
            "audience": "Executive buyers",
            "tone": "Calm and confident",
            "language": "en-US",
        }
    )
    write_json(deck / "brief.json", brief)
    result = style_samples.generate_style_samples(
        deck,
        candidates=("keynote-apple", "swiss-minimal"),
        points="One clear entry point|Fewer meetings|Reusable records",
    )
    assert result["sample"]["language"] == "en-US"
    assert result["sample"]["content_heading"] == "Three key takeaways"
    assert result["sample"]["points"] == [
        "One clear entry point",
        "Fewer meetings",
        "Reusable records",
    ]
    assert [c["slug"] for c in result["candidates"]] == ["keynote-apple", "swiss-minimal"]
    assert len(result["candidates"][0]["slides"]) == 3
    assert len(result["candidates"][1]["slides"]) == 2


def test_flagship_presets_latin_first_font_stacks_and_edge_fade_defaults():
    cjk_first_names = ("source han", "noto sans sc", "noto serif sc", "microsoft yahei", "simsun", "pingfang")
    expected_edge_fade = {
        "editorial-magazine": False,
        "swiss-data": False,
        "keynote-apple": False,
        "cn-launch-stage": True,
        "ink-space": False,
        "riso-duotone": False,
        "woodcut": False,
        "clear-manual": False,
        "papercut": False,
        "art-deco": False,
        "bauhaus": False,
        "qinglv": False,
        "metro": False,
        "pixel": False,
        "glass": False,
        "comic": False,
        "stitch": False,
        "botanic": False,
        "linefield": False,
        "modular": False,
        "strata": False,
        "balance": False,
        "slip": False,
        "taper": False,
        "paperlight": False,
        "guilloche": False,
        "starchart": False,
        "porcelain": False,
        "cutaway": False,
        "nacre": False,
        "surge": False,
        "marble": False,
        "tenon": False,
        "puppet": False,
        "cyanotype": False,
        "caisson": False,
        "garden": False,
        "movement": False,
        "neon": False,
        "bamboo": False,
        "flock": False,
        "still": False,
        "pool": False,
        "alpine": False,
        "cake": False,
        "matchstick": False,
        "terrace": False,
        "fan": False,
        "deepsea": False,
        "bookshelf": False,
        "umbrella": False,
        "chess": False,
        "stamp": False,
        "kite": False,
        "vinyl": False,
        "flapboard": False,
        "tangram": False,
        "harbor": False,
        "lantern": False,
        "flask": False,
        "steamer": False,
        "cabinet": False,
        "piano": False,
        "honeycomb": False,
        "ferris": False,
        "gacha": False,
        "domino": False,
        "billiards": False,
        "lighthouse": False,
        "zipper": False,
        "pencil": False,
        "sushi": False,
        "hourglass": False,
        "archery": False,
        "balloon": False,
        "blocktower": False,
        "dolls": False,
        "knit": False,
        "parking": False,
        "ice": False,
        "toothpaste": False,
        "abacus": False,
        "bowling": False,
        "laundry": False,
        "suitcase": False,
        "eggs": False,
        "elevator": False,
        "jigsaw": False,
        "train": False,
        "bucket": False,
        "keys": False,
        "plug": False,
        "giraffe": False,
        "snowball": False,
        "piggy": False,
        "lights": False,
        "octopus": False,
        "magnet": False,
        "snail": False,
        "chameleon": False,
        "ants": False,
        "owl": False,
        "coffee": False,
        "kangaroo": False,
        "parachute": False,
        "torn": False,
        "opart": False,
        "thermal": False,
        "pointillist": False,
        "scanner": False,
        "receipt": False,
        "lightroom": False,
        "constructivist": False,
        "memphis": False,
        "dotlink": False,
        "maze": False,
        "origami": False,
        "impossible": False,
        "kaleido": False,
        "popups": False,
        "doubleexp": False,
        "clippings": False,
        "exploded": False,
        "blackout": False,
        "clueboard": False,
        "tarot": False,
        "scratch": False,
        "pipes": False,
        "amphora": False,
        "opera": False,
        "treering": False,
        "coaster": False,
        "butterflies": False,
        "rocket": False,
        "disco": False,
        "zengarden": False,
        "radarscope": False,
        "blackboard": False,
        "stickies": False,
        "fossil": False,
        "mahjong": False,
        "longshadow": False,
        "figureground": False,
        "typescale": False,
        "ribbon": False,
        "colossus": False,
        "hanzi": False,
    }
    for name in FLAGSHIP_NAMES:
        data = json.loads((PRESET_DIR / f"{name}.json").read_text(encoding="utf-8"))
        assert data.get("image_edge_fade") is expected_edge_fade[name], name
        for role_name, role_spec in data["type"]["roles"].items():
            first_face = role_spec["family"].split(",")[0].strip().casefold()
            # papercut, stitch and strata set words and digits in one black Chinese face, as in the samples the
            # user saw; Source Serif 4 ships no black weight here, so Latin-first digits would turn thinner
            assert name in ("papercut", "stitch", "strata") or not any(tok in first_face for tok in cjk_first_names), (
                f"{name}.type.roles.{role_name}.family must be Latin-first, got {role_spec['family']!r}"
            )


def test_select_does_not_overwrite_three_style_comparison_board(tmp_path):
    deck = build_deck(tmp_path)
    first = style_samples.generate_style_samples(
        deck,
        candidates=("keynote-apple", "editorial-magazine", "swiss-data"),
    )
    assert first["ok"] is True
    index_path = deck / "style_samples" / "index.html"
    original_html = index_path.read_text(encoding="utf-8")
    assert original_html.count("<svg") == 9

    # 1. --select alone preserves the 3-style comparison board verbatim
    r1 = run_cli(str(deck), "--select", "editorial-magazine", "--json")
    assert r1.returncode == 0, r1.stderr
    assert index_path.read_text(encoding="utf-8") == original_html
    assert json.loads((deck / "style.json").read_text(encoding="utf-8"))["preset"] == "editorial-magazine"

    # 2. Even passing --presets <chosen> --select <chosen> after generation preserves the 3-style board
    r2 = run_cli(str(deck), "--presets", "swiss-data", "--select", "swiss-data", "--json")
    assert r2.returncode == 0, r2.stderr
    assert index_path.read_text(encoding="utf-8") == original_html
    assert json.loads((deck / "style.json").read_text(encoding="utf-8"))["preset"] == "swiss-data"
