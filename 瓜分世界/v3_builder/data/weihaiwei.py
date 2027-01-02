"""The Weihaiwei handover of 25 June 1938: journal entry, two events and their text.
Owner: politics (written by gen_diplomacy.py). Lore: 威海卫交还前夜.md.

GBR holds the only GBR part of STATE_SHANDONG, so "hand over" is set_state_owner on that state.
"""

JOURNAL_ENTRY = """\
je_guafen_weihaiwei = {
	icon = "gfx/interface/icons/event_icons/event_scales.dds"
	group = je_group_historical_content

	activation_description = {
		always = yes
	}

	# added once by history/global; never appears by itself
	is_shown_when_inactive = {
		always = no
	}
	possible = {
		always = no
	}

	status_desc = {
		first_valid = {
			triggered_desc = {
				desc = je_guafen_weihaiwei_status_deferred
				trigger = { has_variable = guafen_wei_deferred }
			}
			desc = je_guafen_weihaiwei_status_open
		}
	}

	outcome = {
		header = je_standard_completion_header
		effect_header = je_standard_on_completion_header
		conclusion_desc = je_guafen_weihaiwei_concluded_desc
		color = "gold_positive"
		trigger = { has_variable = guafen_weihaiwei_settled }
	}

	outcome = {
		conclusion_desc = je_guafen_weihaiwei_concluded_desc
		flags = { hidden invalid_outcome }
		trigger = {
			NOT = { has_variable = guafen_weihaiwei_settled }
			NOT = { s:STATE_SHANDONG = { any_scope_state = { owner ?= ROOT } } }
		}
	}

	weight = 10000
	transferable = no
}
"""

# option effects: (new owner of Weihaiwei or None, {country: relations change}, extra script, ai weight)
_CHINA = ("CJS", "JNB", "SHX", "ZGS", "HNA", "SCG", "GUI")


def _option(event, letter, owner, relations, extra="", ai=5, default=False, trigger=None):
    out = ["\toption = {", f"\t\tname = {event}.{letter}"]
    if default:
        out.append("\t\tdefault_option = yes")
    if trigger:
        out.append(f"\t\ttrigger = {{ {trigger} }}")
    out.append(f"\t\tai_chance = {{ base = {ai} }}")
    if owner:
        out.append(f"\t\ts:STATE_SHANDONG.region_state:GBR ?= {{ set_state_owner = c:{owner} }}")
    for tag, value in relations:
        out.append(f"\t\tif = {{ limit = {{ exists = c:{tag} }} change_relations = {{ country = c:{tag} value = {value} }} }}")
    if extra:
        out.append(f"\t\t{extra}")
    out.append("\t}")
    return "\n".join(out)


def _event(name, video, options):
    return "\n".join([
        f"{name} = {{",
        "\ttype = country_event",
        "\tplacement = root",
        f"\ttitle = {name}.t",
        f"\tdesc = {name}.d",
        f"\tflavor = {name}.f",
        "\tduration = 3",
        f'\tevent_image = {{ video = "{video}" }}',
        '\ton_created_soundeffect = "event:/SFX/UI/Alerts/event_appear"',
        '\ticon = "gfx/interface/icons/event_icons/event_scales.dds"',
        "",
        "\ttrigger = {",
        "\t\tc:GBR ?= this",
        "\t\ts:STATE_SHANDONG = { any_scope_state = { owner ?= ROOT } }",
        "\t\tNOT = { has_variable = guafen_weihaiwei_settled }",
        "\t}",
        "",
        *options,
        "}",
    ])


_SETTLE = "set_variable = guafen_weihaiwei_settled"


def _defer(days):
    return ("set_variable = guafen_wei_deferred\n"
            f"\t\ttrigger_event = {{ id = guafen_weihaiwei.2 days = {days} popup = yes }}")


_TO_GERMANY = (("GER", 25), ("GEA", 25)) + tuple((t, -30 if t in ("CJS", "JNB") else -10) for t in _CHINA) + (("JAP", -10),)
_TO_NANKING = (("CJS", 30), ("GER", -30), ("GEA", -30), ("JNB", -10), ("JAP", -15))
_TO_COMMISSION = (("GJJ", 15), ("FRA", 15), ("GER", 5), ("RUS", 10), ("JAP", -25))

EVENTS = "\n\n".join([
    "namespace = guafen_weihaiwei",
    _event("guafen_weihaiwei.1", "unspecific_steam_ship", [
        _option("guafen_weihaiwei.1", "a", None, (("GEA", 5), ("CJS", 10), ("JNB", 5)), _defer(180), ai=60, default=True),
        _option("guafen_weihaiwei.1", "b", "GEA", _TO_GERMANY, _SETTLE, ai=5, trigger="exists = c:GEA"),
        _option("guafen_weihaiwei.1", "c", "CJS", _TO_NANKING, _SETTLE, ai=10, trigger="exists = c:CJS"),
        # option letters skip d and f: those keys are the event's description and flavour text
        _option("guafen_weihaiwei.1", "g", "GJJ", _TO_COMMISSION, _SETTLE, ai=5, trigger="exists = c:GJJ"),
        _option("guafen_weihaiwei.1", "e", None,
                (("GER", -10), ("GEA", -10), ("CJS", -20), ("JNB", -20), ("SHX", -15)), _defer(90), ai=20),
    ]),
    _event("guafen_weihaiwei.2", "asia_westerners_arriving", [
        _option("guafen_weihaiwei.2", "a", None, (("GER", -10), ("CJS", -15), ("JNB", -15)), _SETTLE, ai=50, default=True),
        _option("guafen_weihaiwei.2", "b", "GEA", _TO_GERMANY, _SETTLE, ai=20, trigger="exists = c:GEA"),
        _option("guafen_weihaiwei.2", "c", "CJS", _TO_NANKING, _SETTLE, ai=30, trigger="exists = c:CJS"),
    ]),
]) + "\n"

LOC_ZH = {
    "je_guafen_weihaiwei": "威海卫交给谁",
    "je_guafen_weihaiwei_reason": "按1923年的续租换文，英国应在1938年6月25日正午把威海卫交还“中国政府”。中国已经没有中央政府。英国有船可以开走，济南有兵可以接防，麻烦出在旧城里那颗印。",
    "je_guafen_weihaiwei_status_open": "城内署员、济南的接收委员、七个地方政府和五国公署都在等伦敦开口。",
    "je_guafen_weihaiwei_status_deferred": "清单分了几张，领土归属一栏还空着。",
    "je_guafen_weihaiwei_concluded_desc": "威海卫的归属有了下文。各国在各自的地图上改了颜色，或者坚持不改。",
    "guafen_weihaiwei.1.t": "六月二十五日正午",
    "guafen_weihaiwei.1.d": "德属东亚总督从济南派出接收委员，声明山东境内原归中国政府的权利已由德国承受。石家庄、南京、太原、长沙、成都、贵阳和杭州推举城内署员接收，西安把电报一字不漏地登上官报。法国在五国公署提议暂归公署，日本代表随即退席。德国的巡洋舰出了青岛，英国驻华舰队奉命留到接收人议定为止。",
    "guafen_weihaiwei.1.f": "第一张：收讫七月份引水员薪洋。第二张：接收威海卫地方一切行政事宜。末张：代表中国政府收回威海卫。",
    "guafen_weihaiwei.1.a": "照领事的折中办法分三张清单，能办的先办",
    "guafen_weihaiwei.1.b": "山东的事归德国：交给德属东亚总督",
    "guafen_weihaiwei.1.c": "认署员为中国政府接收专员，交南京代管",
    "guafen_weihaiwei.1.g": "暂归五国公署",
    "guafen_weihaiwei.1.e": "照旧。明日再改",
    "guafen_weihaiwei.2.t": "末张清单",
    "guafen_weihaiwei.2.d": "引水员早已领了薪水。医院和码头的账目换过了手，只有“代表中国政府收回威海卫”那一张还压在署员的桌上。下议院有人问，英国打算让这张纸放到哪一年。",
    "guafen_weihaiwei.2.f": "照旧。明日再改。",
    "guafen_weihaiwei.2.a": "英国不交。刘公岛继续驻舰",
    "guafen_weihaiwei.2.b": "签给德属东亚总督",
    "guafen_weihaiwei.2.c": "签给南京",
}

LOC_EN = {
    "je_guafen_weihaiwei": "Who Receives Weihaiwei?",
    "je_guafen_weihaiwei_reason": "Under the 1923 exchange of notes Britain is to return Weihaiwei to the 'Government of China' at noon on 25 June 1938. There is no central government of China left.",
    "je_guafen_weihaiwei_status_open": "The city's acting magistrate, the commissioner from Jinan, seven provincial governments and the Five-Power Commission are waiting for London.",
    "je_guafen_weihaiwei_status_deferred": "The handover list has been split; the line for sovereignty is still blank.",
    "je_guafen_weihaiwei_concluded_desc": "Weihaiwei has its answer. Each power changed the colour on its own maps, or refused to.",
    "guafen_weihaiwei.1.t": "Noon, 25 June",
    "guafen_weihaiwei.1.d": "The Governor of German East Asia has sent a commissioner from Jinan: Germany, he says, has succeeded to every right of the Chinese government in Shandong. Seven provincial governments nominate the city's acting magistrate instead. France proposes that the Five-Power Commission hold the territory, and Japan walks out. A German cruiser has left Tsingtao; the China Station has orders to stay.",
    "guafen_weihaiwei.1.f": "List one: received, the harbour pilots' July wages. List two: take over the local administration of Weihaiwei. Last list: recover Weihaiwei on behalf of the Government of China.",
    "guafen_weihaiwei.1.a": "Take the consuls' compromise: three lists, do what can be done",
    "guafen_weihaiwei.1.b": "Shandong is Germany's affair: hand over to German East Asia",
    "guafen_weihaiwei.1.c": "Recognise the magistrate and let Nanking administer",
    "guafen_weihaiwei.1.g": "Leave it with the Five-Power Commission",
    "guafen_weihaiwei.1.e": "As before. Change it tomorrow",
    "guafen_weihaiwei.2.t": "The Last List",
    "guafen_weihaiwei.2.d": "The pilots have long had their wages and the hospital accounts have changed hands. Only the last sheet still lies on the magistrate's desk. The Commons asks how many years it is to lie there.",
    "guafen_weihaiwei.2.f": "As before. Change it tomorrow.",
    "guafen_weihaiwei.2.a": "Britain stays. The ships remain at Liukung Island",
    "guafen_weihaiwei.2.b": "Sign it over to German East Asia",
    "guafen_weihaiwei.2.c": "Sign it over to Nanking",
}
