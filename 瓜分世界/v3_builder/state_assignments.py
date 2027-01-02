"""Complete state & province ownership map for 《瓜分世界》 (1938-06-24).

Covers ALL 676 Victoria 3 land state_regions and the carved provinces xFA10xx.
Single provinces that differ from these rules are listed in data/ownership_overrides.py (applied last).
Provides:
  build_ownership(provs_code_arr, state_regions, vanilla_owners) ->
      dict[state_name] = list[(country_tag, state_type, list[hex_upper])]
Plus renders a full world map PNG and 6 regional zoomed PNGs for visual verification!
"""
import os
import re
import glob
import json
import numpy as np
from PIL import Image, ImageDraw
import sys

import guafen_config as cfg
import genlib
import catalog

Image.MAX_IMAGE_PIXELS = None

MOD_DIR = cfg.MOD_DIR
V3_DIR = cfg.V3_DIR
PREVIEW_DIR = cfg.PREVIEW_DIR


def load_mod_state_regions():
    """Load state_regions preferring guafen_1938/map_data/state_regions overrides."""
    sr = {}
    for base in (os.path.join(V3_DIR, "map_data", "state_regions"), os.path.join(MOD_DIR, "map_data", "state_regions")):
        if not os.path.exists(base):
            continue
        for fp in sorted(glob.glob(os.path.join(base, "*.txt"))):
            bn = os.path.basename(fp)
            if bn == "99_seas.txt":
                continue
            txt = open(fp, encoding="utf-8-sig").read()
            for m in re.finditer(r"^(STATE_[A-Z0-9_]+)\s*=\s*\{(.*?)^\}", txt, re.M | re.S):
                st, body = m.group(1), m.group(2)
                pm = re.search(r"provinces\s*=\s*\{([^}]*)\}", body)
                provs = [p.upper() for p in re.findall(r"x[0-9A-Fa-f]{6}", pm.group(1))] if pm else []
                hubs = {}
                for k in ("city", "port", "farm", "mine", "wood"):
                    hm = re.search(rf'\b{k}\s*=\s*"?(x[0-9A-Fa-f]{{6}})"?', body)
                    if hm:
                        hubs[k] = hm.group(1).upper()
                sr[st] = {"file": bn, "provinces": provs, "hubs": hubs, "raw": body}
    return sr


def load_vanilla_owners():
    txt = open(os.path.join(V3_DIR, "common", "history", "states", "00_states.txt"), encoding="utf-8-sig").read()
    owners = {}  # state -> dict[hex_upper] = vanilla_tag
    for m in re.finditer(r"s:(STATE_[A-Z0-9_]+)\s*=\s*\{(.*?)^\t\}", txt, re.M | re.S):
        st = m.group(1)
        mp = {}
        for cm in re.finditer(r"create_state\s*=\s*\{(.*?)\}", m.group(2), re.S):
            c = re.search(r"country\s*=\s*c:([A-Z0-9_]+)", cm.group(1))
            if c:
                for p in re.findall(r"x[0-9A-Fa-f]{6}", cm.group(1)):
                    mp[p.upper()] = c.group(1)
        owners[st] = mp
    return owners


def load_vanilla_homelands():
    txt = open(os.path.join(V3_DIR, "common", "history", "states", "00_states.txt"), encoding="utf-8-sig").read()
    hl = {}
    for m in re.finditer(r"s:(STATE_[A-Z0-9_]+)\s*=\s*\{(.*?)^\t\}", txt, re.M | re.S):
        st = m.group(1)
        hl[st] = sorted(set(re.findall(r"add_homeland\s*=\s*cu:([a-z0-9_]+)", m.group(2))))
    return hl


# ==============================================================================
# WHOLE-STATE ASSIGNMENTS (every state assigned completely to one tag)
# ==============================================================================
WHOLE = {
    # ---------- 00_west_europe.txt ----------
    # SCA (Sweden + Norway + Denmark + Finland to 1743 + Iceland + Greenland)
    "STATE_SVEALAND": "SCA", "STATE_GOTALAND": "SCA", "STATE_SCANIA": "SCA",
    "STATE_NORRLAND": "SCA", "STATE_GOTLAND": "SCA",
    "STATE_JUTLAND": "SCA", "STATE_ZEALAND": "SCA",
    "STATE_WESTERN_NORWAY": "SCA", "STATE_NORTHERN_NORWAY": "SCA", "STATE_EASTERN_NORWAY": "SCA",
    "STATE_ICELAND": "SCA",
    "STATE_GREENLAND": "GRN",
    # GBR + Ireland
    "STATE_HOME_COUNTIES": "GBR", "STATE_LANCASHIRE": None, # split: Isle of Man (x137263) -> IOM
    "STATE_WALES": "GBR", "STATE_YORKSHIRE": "GBR", "STATE_HIGHLANDS": "GBR",
    "STATE_MIDLANDS": "GBR", "STATE_EAST_ANGLIA": "GBR", "STATE_WEST_COUNTRY": "GBR",
    "STATE_LOWLANDS": "GBR",
    "STATE_ULSTER": None, # split: six counties GBR, Donegal IRE
    "STATE_MUNSTER": "IRE", "STATE_LEINSTER": "IRE", "STATE_CONNAUGHT": "IRE",
    # FRA
    "STATE_ILE_DE_FRANCE": "FRA", "STATE_PROVENCE": "FRA", "STATE_NORMANDY": "FRA",
    "STATE_LANGUEDOC": "FRA", "STATE_RHONE": "FRA", "STATE_FRENCH_LOW_COUNTRIES": "FRA",
    "STATE_PICARDY": "FRA", "STATE_POITOU": "FRA", "STATE_GUYENNE": "FRA",
    "STATE_AUVERGNE_LIMOUSIN": "FRA", "STATE_BRITTANY": "FRA", "STATE_BURGUNDY": "FRA",
    "STATE_CHAMPAGNE": "FRA", "STATE_FRANCHE_COMTE": "FRA", "STATE_LORRAINE": "FRA",
    "STATE_AQUITAINE": "FRA", "STATE_ORLEANS": "FRA", "STATE_MAINE_ANJOU": "FRA",
    # GER (keeps Alsace-Lorraine & Luxembourg!)
    "STATE_ALSACE_LORRAINE": "GER",
    "STATE_POMERANIA": "GER", "STATE_ELBE": "GER", "STATE_WESTPHALIA": "GER",
    "STATE_ANHALT": "GER", "STATE_RHINELAND": "GER", "STATE_NORTH_RHINE": "GER",
    "STATE_BRANDENBURG": "GER", "STATE_SCHLESWIG_HOLSTEIN": "GER",
    "STATE_WURTTEMBERG": "GER", "STATE_BADEN": "GER", "STATE_HANNOVER": "GER",
    "STATE_BRUNSWICK": "GER", "STATE_BAVARIA": "GER", "STATE_FRANCONIA": "GER",
    "STATE_SAXONY": "GER", "STATE_HESSE": "GER", "STATE_MECKLENBURG": "GER", "STATE_RUHR": "GER",
    # NET & BEL & SWI
    "STATE_HOLLAND": "NET", "STATE_FRIESLAND": "NET", "STATE_GELRE": "NET",
    "STATE_WALLONIA": None, "STATE_FLANDERS": "BEL",  # split: Luxembourg -> GER, rest -> BEL
    "STATE_EAST_SWITZERLAND": "SWI", "STATE_WEST_SWITZERLAND": "SWI",
    # KUK (Austria Archduchy + 5 Federal Crown Lands: BOH, HUN, GAL, CRO, VEN!)
    "STATE_AUSTRIA": "KUK", "STATE_BOHEMIA": "BOH", "STATE_MORAVIA": "BOH",
    "STATE_STYRIA": "KUK", "STATE_TYROL": "KUK", "STATE_SOUTH_TYROL": None,  # split: Alto Adige -> KUK, Trentino -> VEN

    # ---------- 01_south_europe.txt ----------
    # ITA (Lombardy, NO Venetia/South Tyrol!)
    "STATE_LOMBARDY": "ITA", "STATE_PIEDMONT": "ITA", "STATE_SARDINIA": "ITA",
    "STATE_UMBRIA": "ITA", "STATE_CAMPANIA": "ITA", "STATE_CALABRIA": "ITA",
    "STATE_APULIA": "ITA", "STATE_ABRUZZO": "ITA", "STATE_EMILIA": "ITA",
    "STATE_TUSCANY": "ITA", "STATE_ROMAGNA": "ITA", "STATE_LAZIO": "ITA", "STATE_SICILY": "ITA",
    # FRA (Corsica, Savoy)
    "STATE_CORSICA": "FRA", "STATE_SAVOY": "FRA",
    # GBR (Malta, Ionian Islands)
    "STATE_MALTA": "MLT", "STATE_IONIAN_ISLANDS": "ION",
    # KUK Federal Crown Lands: VEN (Venetia+Trentino+Friuli), KUK (Slovenia+Istria), CRO (Dalmatia+Croatia+Slavonia)
    "STATE_VENETIA": "VEN", "STATE_SLOVENIA": "KUK", "STATE_DALMATIA": "CRO",
    "STATE_CROATIA": "CRO", "STATE_SLAVONIA": "CRO", "STATE_ISTRIA": None,  # split: Udine/Friuli X108021 -> VEN, Trieste/Istria -> KUK
    # SPA (lost Galicia & Olivenza to POR!)
    "STATE_NEW_CASTILE": "SPA", "STATE_ASTURIAS": "SPA", "STATE_OLD_CASTILE": "SPA",
    "STATE_BASQUE_COUNTRY": "SPA", "STATE_ARAGON": "SPA", "STATE_CATALONIA": "SPA",
    "STATE_BALEARIC_ISLANDS": "SPA", "STATE_LOWER_ANDALUSIA": "SPA",
    "STATE_UPPER_ANDALUSIA": None, # split: Gibraltar (xBC6ED3) -> GBR
    "STATE_EXTREMADURA": None, # split: Olivenza (xFA1003) -> POR
    "STATE_VALENCIA": "SPA", "STATE_MURCIA": "SPA", "STATE_LEON": "SPA",
    "STATE_CANARY_ISLANDS": "SPA",
    # POR (gains Galicia & Olivenza!)
    "STATE_GALICIA": "POR", "STATE_BEIRA": "POR", "STATE_ESTREMADURA": "POR",
    "STATE_ALENTEJO": "POR", "STATE_ENTRE_DOURO_E_MINHO": "POR",
    "STATE_AZORES": "POR", "STATE_MADEIRA": "POR", "STATE_CAPE_VERDE": "CVB",
    # TUR (Balkans stay Ottoman; Greece & Serbia are protectorates!)
    "STATE_EASTERN_THRACE": "TUR", "STATE_DOBRUDJA": "TUR", "STATE_ALBANIA": "TUR",
    "STATE_BOSNIA": "TUR", "STATE_NORTHERN_THRACE": "TUR", "STATE_BULGARIA": "TUR",
    "STATE_MONTENEGRO": "TUR", "STATE_KOSOVO": "TUR", "STATE_CRETE": "TUR",
    "STATE_WEST_AEGEAN_ISLANDS": "GRE", # Euboea & Cyclades -> Greece protectorate (vanilla GRE)
    "STATE_EAST_AEGEAN_ISLANDS": None, # split: Dodecanese (xE011A0) -> DOD (ITA), rest TUR
    "STATE_SKOPIA": "TUR", "STATE_MACEDONIA": "TUR", "STATE_WESTERN_THRACE": "TUR",
    "STATE_SER": None,
    "STATE_WESTERN_SERBIA": None, "STATE_EASTERN_SERBIA": None,  # split: Sandzak & 1878 SE (Nis/Pirot/Vranje) -> TUR
    "STATE_ATTICA": "GRE", "STATE_THESSALIA": None, "STATE_PELOPONNESE": None,  # split: Arta-Volos; Kythira->ION

    # ---------- 02_east_europe.txt ----------
    "STATE_MAZOVIA": "RUS",
    "STATE_LOWER_SILESIA": "GER", "STATE_UPPER_SILESIA": "GER",
    "STATE_GREATER_POLAND": "RUS", "STATE_WEST_PRUSSIA": "GER", "STATE_EAST_PRUSSIA": "GER", "STATE_POSEN": "GER",
    "STATE_LESSER_POLAND": "RUS", # Congress Poland (vanilla POL), NOT Austrian Galicia!
    "STATE_WEST_GALICIA": "GAL", "STATE_EAST_GALICIA": "GAL",
    "STATE_CENTRAL_HUNGARY": "HUN", "STATE_BEKES": "HUN", "STATE_TRANSDANUBIA": "HUN",
    "STATE_DELVIDEK": "HUN", "STATE_BANAT": "HUN", "STATE_SLOVAKIA": "HUN", "STATE_RUTHENIA": "HUN",
    "STATE_SOUTHERN_TRANSYLVANIA": "HUN", "STATE_NORTHERN_TRANSYLVANIA": "HUN", "STATE_BUKOVINA": "GAL",
    "STATE_MOLDAVIA": "MOL", "STATE_WALLACHIA": "WAL",
    "STATE_BESSARABIA": None, # split: north -> MOL, south Budjak -> TUR

    # ---------- 03_north_africa.txt ----------
    "STATE_LOWER_EGYPT": "EGY", "STATE_UPPER_EGYPT": "EGY", "STATE_MIDDLE_EGYPT": "EGY",
    "STATE_EGYPTIAN_DESERT": "EGY", "STATE_MATRUH": "EGY",
    "STATE_SINAI": None, # split by the Suez canal: west bank xC01060 -> EGY, Sinai -> TUR
    "STATE_ERITREA": None, # split: Djibouti/Obock (x9E8FDD) -> DJI (FRA), rest -> ERI (ITA)
    "STATE_DONGOLA": "SUD", "STATE_KORDOFAN": "SUD", "STATE_DARFUR": "SUD", "STATE_BLUE_NILE": "SUD",
    "STATE_MARRAKECH": "MOR", "STATE_FEZ": "MOR", "STATE_INNER_MOROCCO": None,  # split: Ifni -> SSH
    "STATE_AL_RIF": "SMR",
    "STATE_ALGIERS": "ALD", "STATE_CONSTANTINE": "ALD", "STATE_ORAN": "ALD",
    "STATE_TUNISIA": "TUN",
    "STATE_TRIPOLI": "LBY", "STATE_LIBYA": None, "STATE_LIBYAN_DESERT": "LBY",
    "STATE_SAHARA": "ALD", "STATE_EAST_SAHARA": "ALD", "STATE_WEST_SAHARA": "SSH",
    "STATE_MAURITANIA": "FWA", "STATE_INNER_MAURITANIA": "FWA",
    "STATE_EASTERN_MALI": "FWA", "STATE_WESTERN_MALI": "FWA", "STATE_TIMBUKTU": None,
    "STATE_NIGER": "FWA", "STATE_CHAD": "FEA",

    # ---------- 04_subsaharan_africa.txt ----------
    "STATE_IVORY_COAST": "FWA", "STATE_WINDWARD_COAST": "FWA", "STATE_VOLTA": "FWA", "STATE_DAHOMEY": "FWA",
    "STATE_SENEGAL": None, # split: Gambia -> GAM, Casamance (x30EF40) -> PGU, rest -> FWA
    "STATE_GUINEA": None, # split: Portuguese Guinea -> PGU, rest -> FWA
    "STATE_SIERRA_LEONE": "SIL",
    "STATE_LIBERIA": "LIB",
    "STATE_GOLD_COAST": "GDC",
    "STATE_TOGO": "TOG",
    "STATE_HAUSALAND": "NIG", "STATE_BENIN": "NIG", "STATE_YORUBA_STATES": "NIG",
    "STATE_NIGER_DELTA": "NIG", "STATE_OUTER_HAUSALAND": "FWA", "STATE_BORNU": None,  # split: CMR/NIG
    "STATE_NIGERIA": None, "STATE_EAST_HAUSALAND": "NIG",  # split: CMR/NIG
    "STATE_LINDI": "GDA", "STATE_TANGANYIKA": "GDA",
    "STATE_ZANZIBAR": None,  # split: islands -> ZAN, Tanganyika coast -> GDA
    "STATE_KENYA": "BEA", "STATE_RIFT_VALLEY": "BEA",
    "STATE_OROMIA": "AOI", "STATE_AMHARA": "AOI", "STATE_GONDER": "AOI",
    "STATE_SOMALILAND": None, # split: ISQ/WSG -> BSL (GBR), GLD/MJT -> ITS (ITA)
    "STATE_UGANDA": "BUG", "STATE_EQUATORIA": "SUD",
    "STATE_SOUTH_MADAGASCAR": None, # split: Comoros (x606CE0) -> FRA, rest -> MAD
    "STATE_NORTH_MADAGASCAR": "MAD",
    "STATE_MOCAMBIQUE": None, "STATE_LOURENCO_MARQUES": "MOZ",  # split: Nyasaland -> NYS
    "STATE_WADDAI": None, "STATE_UBANGI_SHARI": None, "STATE_CONGO": None,  # split: Neukamerun & Cabinda
    "STATE_NORTH_CAMEROON": None,
    "STATE_SOUTH_CAMEROON": None, # split: Sao Tome (xC02050) -> STP, Bioko (x902089) -> SGN, rest -> CMR
    "STATE_GABON": None, # split: Rio Muni coastal provs -> SGN, rest -> FEA
    "STATE_CONGO_ORIENTALE": "COG", "STATE_KASAI": "COG", "STATE_EQUATEUR": "COG", "STATE_KATANGA": "COG", "STATE_KAZEMBE": None,
    "STATE_BAS_CONGO": "COG", # x0CD600 (east half of Cabinda) -> CAB in ownership_overrides
    "STATE_NORTH_ANGOLA": "ANG", "STATE_SOUTH_ANGOLA": "ANG", "STATE_EAST_ANGOLA": "ANG",
    "STATE_ZAMBIA": "RHO", "STATE_ZAMBEZI": "RHO",
    "STATE_ZAMBEZIA": "MOZ",
    "STATE_NAMAQUALAND": "GSA", "STATE_HEREROLAND": "GSA",
    "STATE_BOTSWANA": None,  # split: Caprivi Strip -> GSA, rest -> BEC
    "STATE_ZULULAND": "SAF", "STATE_VRYSTAAT": "SAF", "STATE_TRANSVAAL": "SAF",
    "STATE_EASTERN_CAPE": "SAF", "STATE_CAPE_COLONY": "SAF", "STATE_NORTHERN_CAPE": "SAF",

    # ---------- 05_north_america.txt ----------
    "STATE_DISTRICT_OF_COLUMBIA": "USA", "STATE_LOUISIANA": "USA", "STATE_NEW_YORK": "USA",
    "STATE_VIRGINIA": "USA", "STATE_ALASKA": "USA", "STATE_WASHINGTON": "USA",
    "STATE_OREGON": "USA", "STATE_IDAHO": "USA", "STATE_COLORADO": "USA",
    "STATE_WYOMING": "USA", "STATE_MONTANA": "USA", "STATE_NORTH_DAKOTA": "USA",
    "STATE_SOUTH_DAKOTA": "USA", "STATE_NEBRASKA": "USA", "STATE_KANSAS": "USA",
    "STATE_OKLAHOMA": "USA", "STATE_ARKANSAS": "USA", "STATE_MISSOURI": "USA",
    "STATE_IOWA": "USA", "STATE_MINNESOTA": "USA", "STATE_WISCONSIN": "USA",
    "STATE_INDIANA": "USA", "STATE_MICHIGAN": "USA", "STATE_OHIO": "USA",
    "STATE_KENTUCKY": "USA", "STATE_TENNESSEE": "USA", "STATE_MISSISSIPPI": "USA",
    "STATE_ALABAMA": "USA", "STATE_FLORIDA": "USA", "STATE_GEORGIA": "USA",
    "STATE_WEST_VIRGINIA": "USA", "STATE_MARYLAND": "USA", "STATE_DELAWARE": "USA",
    "STATE_PENNSYLVANIA": "USA", "STATE_NEW_JERSEY": "USA", "STATE_ILLINOIS": "USA",
    "STATE_RHODE_ISLAND": "USA", "STATE_CONNECTICUT": "USA", "STATE_MASSACHUSETTS": "USA",
    "STATE_NEW_HAMPSHIRE": "USA", "STATE_VERMONT": "USA", "STATE_MAINE": "USA",
    "STATE_NORTH_CAROLINA": "USA", "STATE_UTAH": "USA", "STATE_SOUTH_CAROLINA": "USA",
    "STATE_HAWAIIAN_ISLANDS": "USA", "STATE_TEXAS": "USA", "STATE_NEVADA": "USA",
    "STATE_CALIFORNIA": "USA",
    "STATE_ARIZONA": None, # split: NO Gadsden Purchase! South of Gila River -> MEX
    "STATE_NEW_MEXICO": None, # split: NO Gadsden Purchase! South tip -> MEX
    # Canada & Newfoundland & Bermuda
    "STATE_ONTARIO": "CAN", "STATE_NEW_BRUNSWICK": "CAN", "STATE_QUEBEC": "CAN",
    "STATE_ALBERTA": "CAN", "STATE_BRITISH_COLUMBIA": "CAN", "STATE_SASKATCHEWAN": "CAN",
    "STATE_MANITOBA": "CAN", "STATE_YUKON_TERRITORY": "CAN", "STATE_NORTHWEST_TERRITORIES": "CAN",
    "STATE_NUNAVUT": "CAN",
    "STATE_NEWFOUNDLAND": None, # split: St. Pierre & Miquelon (xFA1006) -> SPM (FRA), rest -> NEW
    "STATE_BERMUDA": "BMU",
    # Mexico (gains Chiapas? NO! Chiapas stays UCA!)
    "STATE_SONORA": "MEX", "STATE_CHIHUAHUA": "MEX", "STATE_RIO_GRANDE": "MEX",
    "STATE_DURANGO": "MEX", "STATE_SINALOA": "MEX", "STATE_BAJIO": "MEX",
    "STATE_YUCATAN": "MEX", "STATE_MEXICO": "MEX", "STATE_VERACRUZ": "MEX",
    "STATE_GUERRERO": "MEX", "STATE_OAXACA": "MEX", "STATE_JALISCO": "MEX",
    "STATE_ZACATECAS": "MEX", "STATE_BAJA_CALIFORNIA": "MEX",
    "STATE_CHIAPAS": "UCA", # stays Spanish Central America!

    # ---------- 06_central_america.txt ----------
    "STATE_SAN_SALVADOR": "UCA", "STATE_HONDURAS": "UCA", "STATE_COSTA_RICA": "UCA",
    "STATE_GUATEMALA": None, # split: Belize (3 GBR provs) -> BLZ, rest -> UCA
    "STATE_NICARAGUA": None, # split: Miskito (4 MKT provs) -> MIS, rest -> UCA
    "STATE_PANAMA": None, # split: Canal Zone (xD0EF40, x910E14) -> USA, rest -> CLM
    "STATE_HAITI": "HAI",
    "STATE_SANTO_DOMINGO": "DOM",
    "STATE_PUERTO_RICO": "PTR",
    "STATE_BAHAMAS": "BAH",
    "STATE_JAMAICA": "JAM",
    "STATE_WEST_INDIES": None, # split: GDL, MTQ, DWI, LWI, WWI, BRB, TTB, CUR, VNZ
    "STATE_WESTERN_CUBA": "USA", "STATE_EASTERN_CUBA": "USA", "STATE_CENTRAL_CUBA": "USA",

    # ---------- 07_south_america.txt ----------
    "STATE_ECUADOR": "CLM", "STATE_ANTIOQUIA": "CLM", "STATE_GUAVIARE": None,
    "STATE_CUNDINAMARCA": "CLM", "STATE_CAUCA": "CLM", "STATE_PASTAZA": "PEU",
    "STATE_GUAYANA": None, # split: BGU, SRM, GUF
    "STATE_ZULIA": "VNZ", "STATE_MIRANDA": "VNZ", "STATE_BOLIVAR": "VNZ",
    "STATE_TARAPACA": "PEU", "STATE_ANTOFAGASTA": "ARG", "STATE_SANTIAGO": "CHL",
    "STATE_LOS_RIOS": "CHL", "STATE_ARAUCANIA": "CHL",
    "STATE_CAJAMARCA": "PEU", "STATE_LIMA": "PEU", "STATE_ICA": "PEU", "STATE_AREQUIPA": "PEU",
    # Upper Peru (Bolivia) went to La Plata per lore!
    "STATE_SANTA_CRUZ": "ARG", "STATE_LA_PAZ": "ARG", "STATE_POTOSI": "ARG",
    "STATE_JUJUY": "ARG", "STATE_ALTO_PARAGUAY": "ARG", "STATE_BAJO_PARAGUAY": "ARG",
    "STATE_BUENOS_AIRES": "ARG", "STATE_PATAGONIA": "ARG", "STATE_RIO_NEGRO": "ARG",
    "STATE_LA_PAMPA": "ARG", "STATE_SANTA_FE": "ARG", "STATE_CORRIENTES": "ARG",
    "STATE_TUCUMAN": "ARG", "STATE_CHACO": "ARG",
    # Uruguay -> POR (via Brazil Personal Union: "乌拉圭驻军的饷银却从里约发来")
    "STATE_URUGUAY": "BRZ",
    # Falklands, South Georgia, St. Helena, Ascension
    "STATE_SOUTH_ATLANTIC_ISLANDS": None, # split: St. Helena (xB5760C) & Ascension (x0CB556) -> SHL, rest -> FLK
    # Brazil Kingdom (POR PU)
    "STATE_PARA": "BRZ", "STATE_MARANHAO": "BRZ", "STATE_AMAZONAS": None, "STATE_ACRE": None,
    "STATE_GOIAS": "BRZ", "STATE_MATO_GROSSO": "BRZ", "STATE_RIO_GRANDE_DO_SUL": "BRZ",
    "STATE_PARANA": "BRZ", "STATE_SANTA_CATARINA": "BRZ", "STATE_SAO_PAULO": "BRZ",
    "STATE_MINAS_GERAIS": "BRZ", "STATE_RIO_DE_JANEIRO": "BRZ", "STATE_BAHIA": "BRZ",
    "STATE_RIO_GRANDE_DO_NORTE": "BRZ", "STATE_CEARA": "BRZ", "STATE_PIAUI": "BRZ",
    "STATE_PARAIBA": "BRZ", "STATE_PERNAMBUCO": "BRZ",

    # ---------- 08_middle_east.txt ----------
    "STATE_NEJD": None, "STATE_HAIL": None, "STATE_OMAN": "OMA",
    "STATE_ABU_DHABI": None, # split: BHN, QTR, ABU, OMA
    "STATE_YEMEN": None, # split: ZAI->YEM, HDJ->TUR, LAH/KAT/MAH->ADE
    "STATE_HEDJAZ": "TUR",
    "STATE_CYPRUS": "TUR",
    "STATE_TRANSJORDAN": "TUR", "STATE_PALESTINE": "TUR", "STATE_LEBANON": "TUR",
    "STATE_SYRIA": "TUR", "STATE_ALEPPO": "TUR", "STATE_BAGHDAD": "TUR",
    "STATE_MOSUL": "TUR", "STATE_DEIR_EZ_ZOR": "TUR",
    "STATE_BASRA": None, # split: Kuwait -> KWT, rest -> TUR
    # Persia 1924 Tripartite Partition:
    "STATE_FARS": None, "STATE_LARISTAN": "BPE", "STATE_KERMAN": None,
    "STATE_SISTAN": None, # split: east/south Baluchistan border -> KAL / BPE, north -> RPE
    "STATE_KHORASAN": None, "STATE_ISFAHAN": None, "STATE_IRAKAJEMI": "RPE", "STATE_SEMNAN": "RPE",
    "STATE_TABRIZ": None, "STATE_URMIA": "TUR",
    "STATE_MAZANDARAN": "RUS", # Caspian provinces -> Russian homeland!
    "STATE_KHUZESTAN": "TUR", "STATE_PERSIAN_KURDISTAN": "TUR", # west of Zagros incl. Abadan!
    "STATE_LURISTAN": None, # split: west (Kermanshah) -> TUR, east -> RPE
    # Ottoman Anatolia & Kars
    "STATE_HUDAVENDIGAR": "TUR", "STATE_AYDIN": "TUR", "STATE_KONYA": "TUR",
    "STATE_KASTAMONU": "TUR", "STATE_DIYARBAKIR": "TUR", "STATE_ADANA": "TUR",
    "STATE_TRABZON": "TUR", "STATE_ERZURUM": "TUR", "STATE_ANKARA": "TUR", "STATE_KARS": None,

    # ---------- 09_central_asia.txt ----------
    "STATE_DAGESTAN": "RUS", "STATE_KUBAN": "RUS", "STATE_ARMENIA": "RUS",
    "STATE_AZERBAIJAN": "RUS", "STATE_GREATER_CAUCASUS": "RUS",
    "STATE_SAMARA": "RUS", "STATE_SARATOV": "RUS", "STATE_ASTRAKHAN": "RUS",
    "STATE_UZBEKIA": None, "STATE_TAJIKISTAN": None,
    "STATE_KIRGHIZIA": "RUS", "STATE_TURKMENIA": None,
    # Afghanistan & Kalat (Gwadar + West Baluchistan!)
    "STATE_HERAT": "AFG", "STATE_BALKH": "AFG", "STATE_KANDAHAR": "AFG", "STATE_KABUL": "AFG", "STATE_CENTRAL_HIGHLANDS": "AFG",
    "STATE_PASHTUNISTAN": "BIC",
    "STATE_QUETTA": "KAL", # Kalat Khanate holds all British & Persian Baluchistan (midasia.py)!
    "STATE_NORTHERN_BALUCHISTAN": "KAL",
    "STATE_BALUCHISTAN": "KAL", # ALL incl. Gwadar (xB7B2BD) & West Baluchistan!
    # Tibet / Himalayas
    "STATE_LHASA": "TIB",
    "STATE_NGARI": "TIB",
    "STATE_HIMALAYAS": "NEP",
    "STATE_EASTERN_HIMALAYAS": None, # split: BHU, SIK, Tibet/South Tibet (Tawang/Arunachal) -> BIC

    # ---------- 10_india.txt ----------
    "STATE_BIHAR": "BIC", "STATE_WEST_BENGAL": None, "STATE_EAST_BENGAL": "BIC",
    "STATE_ASSAM": "BIC", "STATE_DELHI": "BIC", "STATE_AWADH": "BIC", "STATE_AGRA": "BIC",
    "STATE_BUNDELKHAND": "BIC", "STATE_MALWA": "BIC",
    "STATE_KASHMIR": "BIC",
    "STATE_PUNJAB": "BIC", "STATE_HILL_PUNJAB": "BIC", "STATE_CENTRAL_PROVINCES": "BIC",
    "STATE_SINDH": "BIC", "STATE_RAJPUTANA": "BIC", "STATE_ORISSA": "BIC",
    "STATE_CIRCARS": None, "STATE_MYSORE": "BIC", "STATE_TRAVANCORE": None,
    "STATE_KURNOOL": "BIC", "STATE_HYDERABAD": "BIC",
    "STATE_MADRAS": None, # split: Pondicherry (xABADB1) -> PND (FRA), rest -> BIC
    "STATE_BOMBAY": None, # split: Goa (x51F0A0) -> GOA (POR), rest -> BIC
    "STATE_GUJARAT": None, # split: Daman/Diu (xF01160, x0C6CB1) -> GOA (POR), rest -> BIC
    "STATE_CEYLON": None, # split: Maldives (x95AAA3) -> MLD, Chagos (x5B5C22) -> MAU, rest -> CEY
    "STATE_INDIAN_OCEAN_TERRITORY": None, # split: xD690E0->REU, xD0E090->MAU, x60E0B0->SEY
    "STATE_TENASSERIM": None, # split: Pattani/Yala/Narathiwat/Satun -> MLY, rest -> BUR
    "STATE_KACHIN": "BUR", "STATE_SHAN_STATES": "BUR", "STATE_MANDALAY": "BUR",
    "STATE_PEGU": None, "STATE_ARAKAN": "BUR",

    # ---------- 11_east_asia.txt ----------
    # Russian "Yellow Russia" homeland!
    "STATE_DZUNGARIA": "RUS", "STATE_TIANSHAN": None,
    "STATE_ALXA": "RUS", "STATE_NINGXIA": None,
    "STATE_OUTER_MANCHURIA": "RUS",
    "STATE_NORTHERN_MANCHURIA": None,
    "STATE_ULIASTAI": "RUS", "STATE_URGA": "RUS",
    "STATE_HINGGAN": None, # split: north -> RUS, south -> DMZ (1907/1912 secret lines)
    # Manchukuo (JAP)
    "STATE_SOUTHERN_MANCHURIA": None, "STATE_SHENGJING": "DMZ",
    # Shaanxi-Gansu (RUS puppet)
    "STATE_GANSU": None, "STATE_XIAN": "SHG",
    # Tibet (Inner Tibet = Qinghai most + West Sichuan!)
    "STATE_QINGHAI": None,
    "STATE_SICHUAN": None, # split: far west Batang/Litang/Dajianlu -> TIB, rest -> SCG
    "STATE_CHONGQING": "SCG",
    # British China puppets & HKG & NBO
    "STATE_GUIZHOU": None, "STATE_HUNAN": "HNA",
    "STATE_WESTERN_HUBEI": "CJS", "STATE_EASTERN_HUBEI": "CJS",
    "STATE_SOUTHERN_ANHUI": "CJS", "STATE_NORTHERN_ANHUI": None,
    "STATE_NANJING": None,
    "STATE_SUZHOU": None, # split: Pudong (xE9E92E) -> ZGS, rest -> CJS
    "STATE_ZHEJIANG": None, # split: Ningbo (xB09000) -> NBO, Sanmen Bay (xFA1002) -> IEA, rest -> ZGS
    "STATE_JIANGXI": None, # split: Ganzhou/Nan'an/Ningdu (south) -> HKG, rest -> ZGS
    "STATE_SHAOZHOU": None, # split strictly by geometry.json GB vs FR!
    "STATE_GUANGDONG": None, # split: Macao (xB031E0) + West GD + Hainan -> INC, east -> HKG
    "STATE_GUANGXI": None, # split strictly by geometry.json GB vs FR!
    "STATE_YUNNAN": None, # split: Far NW (Dali) -> BUR, rest -> INC
    # Japanese China puppets & colonies
    "STATE_SHANXI": None,
    "STATE_JIANGSU": "JNB",
    "STATE_HENAN": "JNB",
    "STATE_ZHILI": "JNB",
    "STATE_BEIJING": None, # split: Jingjin corridor -> GJJ, Jehol north -> DMZ, rest -> JNB
    "STATE_SHANDONG": None, # split: Weihaiwei (xFA1001) -> GBR, rest -> GEA (GER)
    "STATE_FUJIAN": "FJZ", "STATE_FORMOSA": "TAI",
    # Indochina & Siam split along Menam River
    "STATE_CAMBODIA": "INC", "STATE_TONKIN": "INC", "STATE_ANNAM": "INC",
    "STATE_MEKONG": "INC", "STATE_LAOS": "INC", "STATE_NAKHON_RATCHASIMA": "INC",
    "STATE_BANGKOK": None, # split: x10AFE0 -> BKK, west -> BUR, east -> INC
    "STATE_CHIANG_MAI": None, # split: west of Menam/Nan -> BUR, east -> INC
    # Japan homeland (incl. Korea & Karafuto!)
    "STATE_SAKHALIN": None, # split: AIN/ULT (south) -> JAP, SKH (north) -> RUS
    "STATE_HOKKAIDO": "JAP", "STATE_TOHOKU": "JAP", "STATE_KANTO": "JAP",
    "STATE_TOKAI": "JAP", "STATE_HOKUSHINETSU": "JAP", "STATE_KANSAI": "JAP",
    "STATE_KYOTO": "JAP", "STATE_KYUSHU": "JAP", "STATE_RYUKYU_ISLANDS": "JAP",
    "STATE_CHUGOKU": "JAP", "STATE_SHIKOKU": "JAP",
    "STATE_SEOUL": "JAP", "STATE_BUSAN": "JAP", "STATE_YANGHO": "JAP",
    "STATE_SARIWON": "JAP", "STATE_PYONGYANG": "JAP",

    # ---------- 12_indonesia.txt ----------
    "STATE_MALAYA": "MLY",
    "STATE_NORTH_BORNEO": "SRW",
    "STATE_WEST_BORNEO": "DEI", "STATE_EAST_BORNEO": "DEI",
    "STATE_WEST_JAVA": "DEI", "STATE_EAST_JAVA": None, "STATE_CENTRAL_JAVA": "DEI",  # split: Christmas/Cocos -> MLY
    "STATE_NORTH_SUMATRA": "DEI", "STATE_SOUTH_SUMATRA": "DEI", "STATE_ACEH": "DEI",
    "STATE_WESTERN_NEW_GUINEA": "DEI", "STATE_MOLUCCAS": "DEI", "STATE_CELEBES": "DEI",
    "STATE_SUNDA_ISLANDS": None, # split: Flores/Solor/West&East Timor -> TMR (POR), rest -> DEI
    "STATE_EASTERN_NEW_GUINEA": "NGB", "STATE_BOUGAINVILLE": "NGB",
    "STATE_MINDANAO": "PHI", "STATE_LUZON": "PHI", "STATE_VISAYAS": "PHI",
    "STATE_WEST_MICRONESIA": None, # split: Guam xA7F7E3 -> GUM, x6E4206 -> PHI, rest -> MCR
    "STATE_EAST_MICRONESIA": None, # split: xFA1008 Midway -> USA, x808090 Gilbert&Ellice -> GEI, rest -> MCR
    "STATE_NAURU": "NRU",
    "STATE_SOLOMON_ISLANDS": "SLM",
    "STATE_FIJI": "FJI",
    "STATE_VANUATU": "NHB",
    "STATE_KANAK": "NCL",
    "STATE_TAHITI": None, # split: Easter Island x9A79DC -> CHL, Pitcairn xA000B0 -> PTC, rest -> TAH
    "STATE_TONGA": "SAM", # Samoa + Tonga British Pacific

    # ---------- 13_australasia.txt ----------
    "STATE_NEW_SOUTH_WALES": "AST", "STATE_VICTORIA": "AST", "STATE_TASMANIA": "AST",
    "STATE_QUEENSLAND": "AST", "STATE_SOUTH_AUSTRALIA": "AST",
    "STATE_WESTERN_AUSTRALIA": "AST", "STATE_NORTHERN_TERRITORY": "AST",
    "STATE_NORTH_ISLAND": "NZL", "STATE_SOUTH_ISLAND": "NZL",

    # ---------- 14_siberia.txt ----------
    "STATE_URAL": "RUS", "STATE_TOMSK": "RUS", "STATE_TUVA": "RUS",
    "STATE_TOBOLSK": "RUS", "STATE_UPPER_YENISEYSK": "RUS", "STATE_OB": "RUS",
    "STATE_KAMCHATKA": "RUS", "STATE_OKHOTSK": "RUS", "STATE_YAKUTSK": "RUS",
    "STATE_TRANS_BAIKAL": "RUS", "STATE_IRKUTSK": "RUS",

    # ---------- 15_russia.txt ----------
    "STATE_TALINN": "RUS", "STATE_TARTU": "RUS", "STATE_RIGA": "RUS", "STATE_COURLAND": "RUS",
    "STATE_LITHUANIA": "RUS", "STATE_VILNIUS": "RUS",
    # Finland returned to SCA!
    "STATE_KUOPIO": "SCA", "STATE_UUSIMAA": "SCA", "STATE_ALAND": "SCA",
    "STATE_OSTROBOTHNIA": "SCA", "STATE_OULU": "SCA",
    "STATE_WEST_KARELIA": None, # split: 1743 Kymi line!
    "STATE_EAST_KARELIA": "RUS", "STATE_KOLA": "RUS", "STATE_INGRIA": "RUS",
    "STATE_MOSCOW": "RUS", "STATE_BREST": "RUS", "STATE_VOLHYNIA": "RUS",
    "STATE_KIEV": "RUS", "STATE_ORYOL": "RUS", "STATE_SMOLENSK": "RUS",
    "STATE_MOGILEV": "RUS", "STATE_ARKHANGELSK": "RUS", "STATE_NOVGOROD": "RUS",
    "STATE_CRIMEA": "TUR", # Crimea returned to Ottoman Empire!
    "STATE_KHARKOV": "RUS", "STATE_KURSK": "RUS", "STATE_TVER": "RUS",
    "STATE_CHERSON": "RUS", "STATE_VOLOGDA": "RUS", "STATE_MINSK": "RUS",
    "STATE_ROSTOV": "RUS", "STATE_PERM": "RUS", "STATE_KAZAN": "RUS",
    "STATE_URALSK": "RUS",
    "STATE_KHIVA": None,
    "STATE_SEMIRECHE": "RUS", "STATE_JETISY": "RUS", "STATE_AKMOLINSK": "RUS",
    "STATE_FERGANA": "RUS", "STATE_MERZ": None, "STATE_SYRDARYA": "RUS",
    "STATE_AKTOBE": "RUS", "STATE_KALMYKIA": "RUS", "STATE_NORTH_CAUCASUS": "RUS",
    "STATE_TAURIDA": "RUS", "STATE_TAMBOV": "RUS", "STATE_RYAZAN": "RUS",
    "STATE_VITEBSK": "RUS", "STATE_PSKOV": "RUS", "STATE_YAROSLAVL": "RUS",
    "STATE_NIZHNY_NOVGOROD": "RUS", "STATE_VYATKA": "RUS", "STATE_UFA": "RUS",
    "STATE_SURGUT": "RUS", "STATE_KRASNOYARSK": "RUS", "STATE_ALTAI": "RUS",
    "STATE_BURYATIA": "RUS", "STATE_KOLYMA": "RUS", "STATE_AMUR": "RUS",
    "STATE_CHELYABINSK": "RUS", "STATE_ELIZAVETPOL": "RUS", "STATE_STAVROPOL": "RUS",
    "STATE_CHUVASHIA": "RUS", "STATE_CHERNIHIV": "RUS", "STATE_NENETSIA": "RUS",
    "STATE_TULA": "RUS", "STATE_KOSTROMA": "RUS",
}
WHOLE.pop("STATE_SER", None)


_CENTROID_CACHE = None

def _ensure_centroid_cache(code):
    global _CENTROID_CACHE
    if _CENTROID_CACHE is not None:
        return _CENTROID_CACHE
    # Single vectorized pass over 8192x3616 -> 0.5 sec!
    flat = code.ravel()
    H, W = code.shape
    uniq, inv = np.unique(flat, return_inverse=True)
    counts = np.bincount(inv)
    ys, xs = np.divmod(np.arange(flat.size, dtype=np.int64), W)
    sum_x = np.bincount(inv, weights=xs)
    sum_y = np.bincount(inv, weights=ys)
    _CENTROID_CACHE = {
        f"X{int(u):06X}": (float(sx / c), float(sy / c))
        for u, sx, sy, c in zip(uniq, sum_x, sum_y, counts)
        if c > 0
    }
    return _CENTROID_CACHE

def _prov_centroids(code, provs):
    cache = _ensure_centroid_cache(code)
    return {p: cache.get(p, (0.0, 0.0)) for p in provs}


def build_ownership(code=None, sr=None, v_owners=None):
    if code is None:
        arr = np.array(Image.open(os.path.join(MOD_DIR, "map_data", "provinces.png")).convert("RGB"))
        code = (arr[:, :, 0].astype(np.uint32) << 16) | (arr[:, :, 1].astype(np.uint32) << 8) | arr[:, :, 2].astype(np.uint32)
    if sr is None:
        sr = load_mod_state_regions()
    if v_owners is None:
        v_owners = load_vanilla_owners()

    # Check 100% state coverage
    missing = set(sr.keys()) - set(WHOLE.keys())
    extra = set(WHOLE.keys()) - set(sr.keys())
    assert not missing, f"Unassigned states: {missing}"
    assert not extra, f"Unknown states: {extra}"

    result = {}  # state -> list[(tag, state_type, list[hex])]

    def st_type(tag, st):
        d = catalog.COUNTRIES[tag]
        # Treaty ports / special overseas holdings
        if (st, tag) in (("STATE_SHANDONG", "GBR"), ("STATE_PANAMA", "USA"),
                         ("STATE_UPPER_ANDALUSIA", "GBR"), ("STATE_SOUTH_MADAGASCAR", "FRA")):
            return "unincorporated"
        if tag == "USA" and st in ("STATE_ALASKA", "STATE_HAWAIIAN_ISLANDS", "STATE_EAST_MICRONESIA"):
            return "unincorporated"
        if tag == "USA" and "CUBA" in st:
            return "incorporated"  # Cuba admitted as a state in 1850!
        if tag == "RUS" and st in ("STATE_DZUNGARIA", "STATE_TIANSHAN", "STATE_ALXA", "STATE_NINGXIA",
                                   "STATE_OUTER_MANCHURIA", "STATE_NORTHERN_MANCHURIA", "STATE_HINGGAN",
                                   "STATE_ULIASTAI", "STATE_URGA", "STATE_TUVA", "STATE_MAZANDARAN"):
            return "incorporated"  # Yellow Russia homeland
        if tag == "JAP" and (st in ("STATE_SEOUL", "STATE_BUSAN", "STATE_YANGHO", "STATE_SARIWON", "STATE_PYONGYANG", "STATE_SAKHALIN")):
            return "incorporated"  # Korea & Karafuto homeland
        if tag == "SCA" and st == "STATE_ICELAND":
            return "unincorporated"
        if tag == "FRA" and st in ("STATE_CORSICA", "STATE_SAVOY"):
            return "incorporated"
        if d["overlord"] is None:
            return "incorporated"
        # Inside subjects, capital region is incorporated (rest incorporated for self-gov / colonies)
        return "incorporated"

    def commit_map(st, p_to_tag):
        provs = sr[st]["provinces"]
        assert set(p_to_tag.keys()) == set(provs), (
            f"Mismatch in {st}: missing={set(provs)-set(p_to_tag)} extra={set(p_to_tag)-set(provs)}"
        )
        grouped = {}
        for p in provs:
            t = p_to_tag[p]
            assert t in catalog.COUNTRIES, f"Unknown tag {t} in {st}"
            grouped.setdefault(t, []).append(p)
        result[st] = [(t, st_type(t, st), ps) for t, ps in sorted(grouped.items())]

    # Load exact geometry.json / arabia.py splits (written by geom_exact.py, which must run first;
    # only geom_exact.py itself may call this before the file exists)
    exact_path = os.path.join(cfg.WORK_DIR, "exact_splits.json")
    exact_splits = json.load(open(exact_path, encoding="utf-8")) if os.path.exists(exact_path) else {}
    stale = sorted(st for st, m in exact_splits.items() if st in sr and set(m) != set(sr[st]["provinces"]))
    if stale:  # never fall back to the rough heuristics silently
        raise RuntimeError(f"exact_splits.json does not match the current provinces of {stale}; re-run geom_exact.py")

    for st, owner in WHOLE.items():
        provs = sr[st]["provinces"]
        if st in exact_splits and set(exact_splits[st].keys()) == set(provs):
            commit_map(st, exact_splits[st])
            continue
        if owner is not None:
            result[st] = [(owner, st_type(owner, st), list(provs))]
            continue

        vo = v_owners.get(st, {})
        c = _prov_centroids(code, provs)
        pm = {}

        if st == "STATE_LANCASHIRE":
            pm = {p: ("IOM" if p == "X137263" else "GBR") for p in provs}
        elif st == "STATE_ULSTER":
            ire_set = {"XA0C0E0"}
            pm = {p: ("IRE" if p in ire_set else "GBR") for p in provs}
        elif st == "STATE_UPPER_ANDALUSIA":
            pm = {p: ("GBR" if p == "XBC6ED3" else "SPA") for p in provs}
        elif st == "STATE_EXTREMADURA":
            pm = {p: ("POR" if p == "XFA1003" else "SPA") for p in provs}
        elif st == "STATE_EAST_AEGEAN_ISLANDS":
            pm = {p: ("DOD" if p == "XE011A0" else "TUR") for p in provs}
        elif st == "STATE_BESSARABIA":
            budjak = {"XB0E0A0", "X6BF7B8", "X8955DF", "X5F2259", "X23621B", "X712161"}
            pm = {p: ("TUR" if p in budjak else "MOL") for p in provs}
        elif st == "STATE_WEST_KARELIA":
            # 1743 Kymi River line: west side -> SCA, Vyborg & east -> RUS
            sca_set = {"X3EFDA0", "X1E964A", "X934610"}
            pm = {p: ("SCA" if p in sca_set else "RUS") for p in provs}
        elif st == "STATE_SINAI":
            pm = {p: ("EGY" if p == "XC01060" else "TUR") for p in provs}
        elif st == "STATE_PANAMA":
            pm = {p: ("USA" if p in ("XD0EF40", "X910E14") else "CLM") for p in provs}
        elif st == "STATE_ERITREA":
            pm = {p: ("DJI" if p == "X9E8FDD" else "ERI") for p in provs}
        elif st == "STATE_SENEGAL":
            for p in provs:
                if p in ("XD633FE", "XF8E5E2"):
                    pm[p] = "GAM"
                elif p == "X30EF40":
                    pm[p] = "PGU" # Casamance swapped for Macao!
                else:
                    pm[p] = "FWA"
        elif st == "STATE_GUINEA":
            for p in provs:
                if vo.get(p) in ("KBU", "POR") or p in ("X7486F1", "X04FDE5", "X146701", "X9933B7", "X6D295A"):
                    pm[p] = "PGU"
                else:
                    pm[p] = "FWA"
        elif st == "STATE_SOMALILAND":
            for p in provs:
                if vo.get(p) in ("ISQ", "WSG"):
                    pm[p] = "BSL"
                else:
                    pm[p] = "ITS"
        elif st == "STATE_SOUTH_MADAGASCAR":
            pm = {p: ("FRA" if p == "X606CE0" else "MAD") for p in provs}
        elif st == "STATE_SOUTH_CAMEROON":
            for p in provs:
                if p == "XC02050":
                    pm[p] = "STP"
                elif p == "X902089":
                    pm[p] = "SGN"
                else:
                    pm[p] = "CMR"
        elif st == "STATE_GABON":
            sgn_set = {"X3BD4AD", "X3DD6EF", "X402090"}
            pm = {p: ("SGN" if p in sgn_set else "FEA") for p in provs}
        elif st == "STATE_ARIZONA":
            # Gila River line (~32.7°N -> y ~ 1300-1325); keep southern border strip (no Gadsden) -> MEX
            ys = [c[p][1] for p in provs]
            ymax = max(ys)
            pm = {p: ("MEX" if c[p][1] > ymax - 16 else "USA") for p in provs}
        elif st == "STATE_NEW_MEXICO":
            ys = [c[p][1] for p in provs]
            ymax = max(ys)
            pm = {p: ("MEX" if c[p][1] > ymax - 12 and c[p][0] < np.mean([c[q][0] for q in provs]) else "USA") for p in provs}
        elif st == "STATE_NEWFOUNDLAND":
            pm = {p: ("SPM" if p == "X1FA5AC" else "NEW") for p in provs}
        elif st == "STATE_GUATEMALA":
            pm = {p: ("BLZ" if vo.get(p) == "GBR" else "UCA") for p in provs}
        elif st == "STATE_NICARAGUA":
            pm = {p: ("MIS" if vo.get(p) == "MKT" else "UCA") for p in provs}
        elif st == "STATE_GUAYANA":
            m_g = {"NET": "SRM", "FRA": "GUF", "GBR": "BGU"}
            pm = {p: m_g.get(vo.get(p), "BGU") for p in provs}
        elif st == "STATE_WEST_INDIES":
            for p in provs:
                if p in ("X33895B", "XFA1007"):
                    pm[p] = "GDL"
                elif p in ("X9C52CA",):
                    pm[p] = "MTQ"
                elif p == "X30F080":
                    pm[p] = "DWI"
                elif p in ("X606060", "X89337A", "X89334D", "X335389", "X70F001"):
                    pm[p] = "LWI"
                elif p in ("X5299CA", "X446C63", "XF0F001"):
                    pm[p] = "WWI"
                elif p == "X445B6C":
                    pm[p] = "BRB"
                elif p in ("X707080", "XD496B1"):
                    pm[p] = "TTB"
                elif p in ("XB03080", "XECC061", "X1D9B6B"):
                    pm[p] = "CUR"
                elif p == "XF07001":
                    pm[p] = "VNZ"
                else:
                    pm[p] = "LWI"
        elif st == "STATE_SOUTH_ATLANTIC_ISLANDS":
            pm = {p: ("SHL" if p in ("XB5760C", "X0CB556") else "FLK") for p in provs}
        elif st == "STATE_ABU_DHABI":
            for p in provs:
                if p == "X505AE0":
                    pm[p] = "BHN"
                elif p in ("X2768F8", "XEF5020"):
                    pm[p] = "QTR"
                elif p == "X0DC972":
                    pm[p] = "OMA"
                else:
                    pm[p] = "ABU"
        elif st == "STATE_BASRA":
            kwt_set = {"X00F060", "X68C89A"}
            pm = {p: ("KWT" if p in kwt_set else "TUR") for p in provs}
        elif st == "STATE_YEMEN":
            for p in provs:
                vo_p = vo.get(p)
                if vo_p == "ZAI":
                    pm[p] = "YEM"
                elif vo_p == "HDJ":
                    pm[p] = "TUR"
                else:
                    pm[p] = "ADE" # LAH, KAT, MAH (incl. Socotra)
        elif st == "STATE_LURISTAN":
            xs = [c[p][0] for p in provs]
            xmid = float(np.median(xs))
            pm = {p: ("TUR" if c[p][0] < xmid else "RPE") for p in provs}
        elif st == "STATE_SISTAN":
            ys = [c[p][1] for p in provs]
            xs = [c[p][0] for p in provs]
            xmid, ymid = float(np.percentile(xs, 60)), float(np.median(ys))
            for p in provs:
                px, py = c[p]
                if px > xmid and py > ymid - 5:
                    pm[p] = "KAL"
                elif py > ymid + 10:
                    pm[p] = "BPE"
                else:
                    pm[p] = "RPE"
        elif st == "STATE_NGARI":
            # Far NW Aksai Chin corner -> BIC
            xs = [c[p][0] for p in provs]
            ys = [c[p][1] for p in provs]
            x0, y0 = float(np.percentile(xs, 12)), float(np.percentile(ys, 15))
            pm = {p: ("BIC" if (c[p][0] <= x0 and c[p][1] <= y0 + 18) else "TIB") for p in provs}
        elif st == "STATE_EASTERN_HIMALAYAS":
            for p in provs:
                if vo.get(p) == "BHU":
                    pm[p] = "BHU"
                elif vo.get(p) == "SIK" or p == "XE0B0E0":
                    pm[p] = "SIK"
                else:
                    pm[p] = "BIC" # South Tibet ceded to British India in 1914 Simla!
        elif st == "STATE_MADRAS":
            pm = {p: ("PND" if p == "XABADB1" else "BIC") for p in provs}
        elif st == "STATE_BOMBAY":
            pm = {p: ("GOA" if p == "X51F0A0" else "BIC") for p in provs}
        elif st == "STATE_GUJARAT":
            pm = {p: ("GOA" if p in ("XF01160", "X0C6CB1") else "BIC") for p in provs}
        elif st == "STATE_CEYLON":
            for p in provs:
                if p == "X95AAA3":
                    pm[p] = "MLD"
                elif p == "X5B5C22":
                    pm[p] = "MAU"
                else:
                    pm[p] = "CEY"
        elif st == "STATE_INDIAN_OCEAN_TERRITORY":
            pm = {p: ("REU" if p == "XD690E0" else ("SEY" if p == "X60E0B0" else "MAU")) for p in provs}
        elif st == "STATE_TENASSERIM":
            # Southernmost Malay provinces (Pattani, Yala, Narathiwat, Satun) -> MLY
            # Look at siam_malaya.png: y > 1955 or x >= 6380 in south
            for p in provs:
                if c[p][1] > 1962:
                    pm[p] = "MLY"
                else:
                    pm[p] = "BUR"
        elif st == "STATE_HINGGAN":
            # 1907/1912 Russo-Japanese secret treaty lines: north -> RUS, south/east edge -> DMZ
            for p in provs:
                px, py = c[p]
                if py > 1030 and px > 6840:
                    pm[p] = "DMZ"
                else:
                    pm[p] = "RUS"
        elif st == "STATE_SICHUAN":
            # Far west Inner Tibet (Batang/Litang/Dajianlu) -> TIB
            xs = [c[p][0] for p in provs]
            xcut = float(np.percentile(xs, 32))
            pm = {p: ("TIB" if c[p][0] < xcut else "SCG") for p in provs}
        elif st == "STATE_SUZHOU":
            pm = {p: ("ZGS" if p == "XE9E92E" else "CJS") for p in provs}
        elif st == "STATE_ZHEJIANG":
            for p in provs:
                if p in ("XB09000", "X9C0372"):
                    pm[p] = "NBO"
                elif p == "XC7DEC3":
                    pm[p] = "IEA"
                else:
                    pm[p] = "ZGS"
        elif st == "STATE_JIANGXI":
            # Southernmost prefectures (Ganzhou, Nan'an, Ningdu) -> HKG, rest -> ZGS
            ys = [c[p][1] for p in provs]
            ycut = float(np.percentile(ys, 66))
            pm = {p: ("HKG" if c[p][1] > ycut else "ZGS") for p in provs}
        elif st == "STATE_GUANGDONG":
            pm = {p: "INC" for p in provs}
            pm["XB031E0"] = "INC" # Macao -> French Indochina!
        elif st == "STATE_GUANGXI":
            # North (Guilin, Qingyuan, Hechi) -> HKG; South (Nanning, Qinzhou, Wuzhou west) -> INC
            ys = [c[p][1] for p in provs]
            ycut = float(np.percentile(ys, 48))
            pm = {p: ("HKG" if c[p][1] < ycut else "INC") for p in provs}
        elif st == "STATE_YUNNAN":
            # Far NW corner (Dali) -> BUR (British Indochina), rest -> INC
            xs = [c[p][0] for p in provs]
            ys = [c[p][1] for p in provs]
            xcut = float(np.percentile(xs, 26))
            ycut = float(np.percentile(ys, 52))
            pm = {p: ("BUR" if (c[p][0] < xcut and c[p][1] < ycut) else "INC") for p in provs}
        elif st == "STATE_BEIJING":
            # Jingjin 5-power corridor: contiguous Beijing -> Langfang -> Tianjin -> Tanggu/Changlu -> Tangshan -> Qinhuangdao -> Shanhaiguan
            gjj = {
                "X9BB46B", "XB6039C", "XB00D9D", "X15C9C0", "X762B45", "X1E1B11",
                "XD13996", "XE60560", "XAF5387", "X4BECCA", "X58AFAC", "XF1EF03", "X6A5736",
            }
            # Rehe/Chengde north of Great Wall -> DMZ
            mnc = {
                "X6AB0FB", "X248784", "X6376AC", "X3C6EFC", "X2BA1CE", "X84B446",
                "X8D47D0", "X3F46FB", "X61E0DD", "X5F795B", "XB17E6B", "X88FF71",
                "XC905ED", "X49C04A", "X0F88C8", "X0DC804", "X0E8D56",
            }
            for p in provs:
                if p in gjj:
                    pm[p] = "GJJ"
                elif p in mnc or c[p][1] < 1098:
                    pm[p] = "DMZ"
                else:
                    pm[p] = "JNB"
        elif st == "STATE_SHANDONG":
            pm = {p: ("GBR" if p == "XBAA1D3" else "GEA") for p in provs}
        elif st == "STATE_BANGKOK":
            bkk_west = {
                "X154B0D", "X060F5C", "XF36077", "X98384C", "X09DC04",
                "XADC4DA", "XA0084E", "XAD234F", "X194621", "XDF3CAD",
                "X10AFE0", "X20DFD0",
            }
            for p in provs:
                if p in bkk_west:
                    pm[p] = "BUR"
                else:
                    pm[p] = "INC"
        elif st == "STATE_CHIANG_MAI":
            # Split along Nan/Menam River roughly longitude median
            xs = [c[p][0] for p in provs]
            xmid = float(np.percentile(xs, 55))
            pm = {p: ("BUR" if c[p][0] < xmid else "INC") for p in provs}
        elif st == "STATE_SAKHALIN":
            # South Sakhalin / Karafuto (AIN, ULT) + Kurils -> JAP; North (SKH) -> RUS
            for p in provs:
                if vo.get(p) == "SKH":
                    pm[p] = "RUS"
                else:
                    pm[p] = "JAP"
        elif st == "STATE_SUNDA_ISLANDS":
            tmr = {"X4EE71E", "X3CCE91", "X7F4592", "X5F978F", "XCF8A98", "X699245", "X908090", "X929145", "X7D205E"}
            pm = {p: ("TMR" if p in tmr else "DEI") for p in provs}
        elif st == "STATE_WEST_MICRONESIA":
            for p in provs:
                if p == "XA7F7E3":
                    pm[p] = "GUM"
                elif p == "X6E4206":
                    pm[p] = "PHI"
                else:
                    pm[p] = "MCR"
        elif st == "STATE_EAST_MICRONESIA":
            for p in provs:
                if p == "XFA1008":
                    pm[p] = "USA"
                elif p == "X808090":
                    pm[p] = "GEI"
                else:
                    pm[p] = "MCR"
        elif st == "STATE_TAHITI":
            for p in provs:
                if p == "X9A79DC":
                    pm[p] = "CHL"
                elif p == "XA000B0":
                    pm[p] = "PTC"
                else:
                    pm[p] = "TAH"
        else:
            raise RuntimeError(f"Unhandled split state: {st}")

        commit_map(st, pm)

    apply_overrides(result, commit_map)
    return result


def apply_overrides(result, commit_map):
    """data/ownership_overrides.py has the last word: applied after every rule above and after exact_splits.json."""
    table = genlib.load_data("ownership_overrides").PROVINCES
    left = dict(table)
    for st in list(result):
        pm = {p: t for t, _, ps in result[st] for p in ps}
        hit = [p for p in pm if p in left]
        if not hit:
            continue
        for p in hit:
            pm[p] = left.pop(p)
        commit_map(st, pm)
    if left:
        raise RuntimeError(f"ownership_overrides names provinces that are in no state region: {sorted(left)}")


def render_previews(ownership, code, sr):
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    H, W = code.shape
    # Build LUT: TRUE overlord color (NO random RGB jitter!) so previews match V3's use_overlord_map_color = yes!
    cmap = {}
    ov_ids = {}
    all_ovs = sorted({(catalog.COUNTRIES[t]["overlord"] or t) for t in catalog.COUNTRIES})
    for i, o in enumerate(all_ovs):
        ov_ids[o] = i + 1
    for st, entries in ownership.items():
        for tag, styp, ps in entries:
            d = catalog.COUNTRIES[tag]
            col = d["color"]
            ov = d["overlord"] or tag
            for p in ps:
                cmap[int(p[1:], 16)] = (col, tag, ov_ids[ov])

    # Fast vectorized mapping via LUT arrays (0x1000000 entries = 48 MB RGB, instantaneous!)
    tag_ids = {t: i + 1 for i, t in enumerate(sorted(catalog.COUNTRIES.keys()))}
    lut_rgb = np.full((1 << 24, 3), (38, 62, 82), dtype=np.uint8)
    lut_tid = np.zeros(1 << 24, dtype=np.uint16)
    lut_oid = np.zeros(1 << 24, dtype=np.uint8)
    for iv, (col, tag, oid) in cmap.items():
        lut_rgb[iv] = col
        lut_tid[iv] = tag_ids[tag]
        lut_oid[iv] = oid

    def draw_borders(arr_rgb, tid_g, oid_g):
        # Sovereign border = crisp dark line; internal dependency border = thin soft grey line
        e_sov = np.zeros(tid_g.shape, dtype=bool)
        e_sov[:-1, :] |= (oid_g[:-1, :] != oid_g[1:, :]) & ((oid_g[:-1, :] > 0) | (oid_g[1:, :] > 0))
        e_sov[:, :-1] |= (oid_g[:, :-1] != oid_g[:, 1:]) & ((oid_g[:, :-1] > 0) | (oid_g[:, 1:] > 0))
        e_dep = np.zeros(tid_g.shape, dtype=bool)
        e_dep[:-1, :] |= (tid_g[:-1, :] != tid_g[1:, :]) & ~e_sov[:-1, :]
        e_dep[:, :-1] |= (tid_g[:, :-1] != tid_g[:, 1:]) & ~e_sov[:, :-1]
        arr_rgb[e_dep] = (92, 92, 92)
        arr_rgb[e_sov] = (14, 14, 14)

    # Full-world downsampled by 4 (2048x904)
    small = code[::4, ::4]
    rgb = lut_rgb[small].copy()
    draw_borders(rgb, lut_tid[small], lut_oid[small])
    Image.fromarray(rgb).save(os.path.join(PREVIEW_DIR, "world.png"))

    # Zoomed crops
    id_to_tag = {v: k for k, v in tag_ids.items()}
    crops = {
        "east_asia": (6000, 820, 7250, 1850, 1),
        "china_coast": (6500, 1060, 6950, 1700, 2),
        "europe": (3850, 420, 5050, 1300, 2),
        "middle_east": (4750, 1100, 5600, 1900, 2),
        "se_asia_india": (5600, 1250, 6750, 2350, 1),
        "americas_carib": (1800, 1250, 2850, 2050, 2),
        "south_america": (2200, 1950, 3200, 3550, 1),
        "sw_us": (1300, 1200, 1850, 1550, 3),
        "west_africa_guinea": (3650, 1700, 3950, 1960, 4),
    }
    for name, (x0, y0, x1, y1, scale) in crops.items():
        sub = code[y0:y1, x0:x1]
        out = lut_rgb[sub].copy()
        tgrid = lut_tid[sub]
        draw_borders(out, tgrid, lut_oid[sub])
        pil = Image.fromarray(out)
        if scale > 1:
            pil = pil.resize(((x1 - x0) * scale, (y1 - y0) * scale), Image.NEAREST)
        d = ImageDraw.Draw(pil)
        for tid in np.unique(tgrid):
            if tid == 0:
                continue
            ys, xs = np.where(tgrid == tid)
            cx, cy = int(xs.mean() * scale), int(ys.mean() * scale)
            d.text((cx - 8, cy - 5), id_to_tag[int(tid)], fill=(255, 255, 255))
        pil.save(os.path.join(PREVIEW_DIR, f"{name}.png"))
    print(f"Rendered world + {len(crops)} regional previews to {PREVIEW_DIR}")


def main(previews=None):
    arr = np.array(Image.open(os.path.join(MOD_DIR, "map_data", "provinces.png")).convert("RGB"))
    code = (arr[:, :, 0].astype(np.uint32) << 16) | (arr[:, :, 1].astype(np.uint32) << 8) | arr[:, :, 2].astype(np.uint32)
    sr = load_mod_state_regions()
    vo = load_vanilla_owners()
    own = build_ownership(code, sr, vo)

    # Audit: every country in catalog owns at least 1 province!
    owned_counts = {}
    for st, entries in own.items():
        for tag, styp, ps in entries:
            owned_counts[tag] = owned_counts.get(tag, 0) + len(ps)
    no_land = sorted(set(catalog.COUNTRIES.keys()) - set(owned_counts.keys()))
    print(f"Total states assigned: {len(own)}, Active countries: {len(owned_counts)}/{len(catalog.COUNTRIES)}")
    if no_land:
        print("WARNING countries with NO land:", no_land)
    # Verify every country's capital state actually has a province owned by that country!
    bad_caps = []
    for tag, d in catalog.COUNTRIES.items():
        cap = d["capital"]
        owners_in_cap = {t for t, _, _ in own.get(cap, [])}
        if tag not in owners_in_cap:
            bad_caps.append((tag, cap, owners_in_cap))
    if bad_caps:
        print("WARNING capital mismatches:", bad_caps)

    # Save JSON snapshot
    out_json = os.path.join(cfg.WORK_DIR, "ownership.json")
    os.makedirs(cfg.WORK_DIR, exist_ok=True)
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(own, f, ensure_ascii=False)
    print("Saved", out_json)

    if previews if previews is not None else os.environ.get("GUAFEN_PREVIEWS") == "1":
        render_previews(own, code, sr)
    if no_land or bad_caps:
        raise SystemExit("countries without land or capital: fix before building")


if __name__ == "__main__":
    main(previews=True)
