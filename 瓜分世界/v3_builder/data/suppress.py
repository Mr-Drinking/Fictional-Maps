"""What gen_suppress.py switches off, and why. Owner: politics.

Everything listed must exist in the game or Tech & Res; a name that disappears stops the build.
Not listed = deliberately kept (generic systems: development, demography, liberty index, global
warming, companies and prestige goods, strikes, law enactment, elections, revolutions, disasters ...).
"""

# ---------------------------------------------------------------- journal entries (never activate)
JOURNAL_ENTRIES = """
# 19th century patronage and society
je_romanticism je_realism je_camera je_film je_belle_epoque je_communism_1 je_liberalism_1
je_corn_laws je_war_nursing je_opium je_scotland_yard je_nihilist_movement je_the_hungry_forties
je_grunderzeit je_springtime_of_the_peoples je_forest_of_bayonets je_the_paris_commune_display
je_positivist_movement je_reform_or_revolution je_autocracy
je_sagrada_familia je_pena_palace je_gran_teatro je_atocha_railway je_manila_cathedral je_kaiserforum
je_victoria_terminus je_cristo_redentor

# things this world has already done (dominions, unifications, railways, conquests)
je_canada je_australia je_german_unification_idea je_german_unification je_schleswig_holstein_question
je_risorgimento je_trans_siberian_railway je_trans_continental_railway je_canada_pacific_railway
je_india_railway je_meiji_restoration je_tenpo_crisis je_taming_the_north je_colonize_korea
je_reform_indies je_age_of_princes je_scramble_for_africa je_free_state je_colonial_administration
je_conquest_of_tetouan je_western_saharan_conquest je_portuguese_colonialism je_oregon je_patagonia
je_the_eastern_border je_conquest_of_central_asia je_circassian_expulsions je_veiled_protectorate
je_struggle_for_the_highveld je_hawaii je_hawaiian_interest je_unite_the_nations je_alaska je_sale_of_alaska

# new states and nationalisms that no great power backs here
je_greek_nationalism je_unite_the_principalities je_balkan_national_awakenings je_the_balkan_league
je_prussia_of_the_balkans je_yugoslavia je_christ_of_nations je_poland_lithuania
je_gran_colombia je_la_plata je_andean_federation je_south_american_national_identity_emergence
je_la_trinitaria je_iberia je_portugal_and_brazil je_filipino_ethnogenesis je_philippines_main
je_communal_divides je_dravidian_movement je_india_home_rule je_india_nationalism
je_india_non_cooperation_movement je_federation_of_india je_imperialism_of_promise
je_ukraine_cultural_renaissance je_belarus_cultural_renaissance je_arabia_unification je_decolonization

# crises of real history that never happened here
je_bolsheviks je_russian_revolution je_rlit_crossroads je_russification je_the_grand_collapse
je_great_eastern_crisis je_eastern_question_russia je_the_krakow_uprising je_french_natural_borders
je_confederation_of_the_rhine je_austrian_neo_absolutism je_standestaat je_danubian_federation
je_austrian_empire_collapse je_ottoman_empire_collapse ztr_je_russian_absolutism
je_the_two_spains je_spain_glorious_revolution_dummy je_spanish_new_world_dummy
je_spa_economic_regeneration_master je_portugal_regeneration je_brazil_navy je_agricultural_development
je_coffee_with_milk je_populist_unrest je_south_america_migration je_central_america_migration
je_american_west_migration je_boxer_rebellion je_chinese_missions je_heavenly_kingdom_main
je_reunify_china ztr_je_the_future_of_china ztr_je_chinese_communist_front ztr_je_two_chinas_accord
je_ryukyu_rivalry je_donghak_movement je_france_pop je_irish_independence

# the 1836 Great Game
je_chinese_concessions je_acquire_korean_protectorate je_disrupt_russian_caucasus
je_counter_russian_pacific_influence je_consolidate_british_india je_pamir_expedition_objective
je_maintain_afghan_protectorate je_secure_influence_over_persia je_consolidate_persia
je_achieve_sovereignty je_consolidate_afghanistan
"""

# ---------------------------------------------------------------- decisions (hidden)
DECISIONS = """
# expeditions to places long since mapped
central_africa_expedition congo_river_expedition niger_river_expedition antarctica_expedition
tibet_expedition west_america_expedition
# events already past, or contrary to the map
revive_olympic_games_decision establish_pact_with_nafusis decision_found_budapest
decision_move_capital_to_buda british_raj_decision make_delhi_capital durrand_line manifest_destiny
italy_move_capital_to_rome france_retour_des_cendres france_annex_savoy sell_savoy
france_annex_luxembourg goa_decision macao_decision transfer_ionian_islands_decision pink_map
revoke_fernando_po rom_annex_trs jap_abolish_edo_system princely_state_decision
# the monarchs of this world stay
decision_revoke_banishment_law decision_depose_ruling_dynasty decision_reorganize_iberian_crowns
decision_restore_kingdom_of_brazil
# no Great War: no League of Nations, no United Nations
enter_ztr_society_of_nations un_foundation
"""

# ---------------------------------------------------------------- formable countries (hidden)
FORMATIONS = """
ENG PRU SWE IBE GCO FND YUG ROM BYZ PLC POL CZH HRE RHN NGF SGF FSA ARA ATL
"""

# ---------------------------------------------------------------- events
# every event of these files is switched off (paths below events/)
EVENT_FILES = """
agitators_events/historic_agitator_events.txt agitators_events/garibaldi_events.txt
agitators_events/dreyfus_events.txt agitators_events/algeria_events.txt
agitators_events/silkworm_diseases.txt
american_civil_war/acw_events.txt american_civil_war/acw_followup_events.txt
american_civil_war/00_fsa_events.txt
balkans_events/00_ip3_hungary_events.txt balkans_events/04_ip3_austria_events.txt
balkans_events/eastern_question.txt balkans_events/national_awakening.txt
brazil/amazonas.txt brazil/caudillo.txt brazil/paraguay.txt brazil/peru_bolivia.txt
brazil/positivism.txt brazil/south_america_migration.txt brazil/pedro_brazil_events.txt
cholera.txt egyptian_crisis_events.txt french_pretenders.txt french_pretenders_pulse.txt
german_unification.txt indochina.txt karl_marx_events.txt krakatoa_events.txt krakow_events.txt
meiji_restoration.txt metro_events.txt native_resettlement.txt nemo_events.txt nihilism.txt
opium_wars_events.txt oscar_wilde.txt patagonia.txt peoples_springtime.txt poland_events.txt
prostitution_events.txt rlit_cluster1_golden_age.txt rlit_cluster2_crossroads.txt russia_events.txt
russia_events/ip5_historic_agitator_events.txt russia_events/ip5_russian_events_03.txt
soi_events/00_ep1_afghanistan_events.txt soi_events/00_ep1_caucasus_events.txt
soi_events/00_ep1_korea_events.txt soi_events/00_ep1_persia_events.txt
spooky_halloween_events.txt tanzimat_events.txt titanic_events.txt treaty_of_london_events.txt
tunguska.txt utopians.txt vampire_panic_events.txt texan_war_of_independence_events.txt
australia_events.txt dreadnought_hoax.txt
iberia_events/dominican_events.txt iberia_events/iberian_union_events.txt
iberia_events/portugal_single_fire_events_1.txt iberia_events/portuguese_monarchy_events.txt
iberia_events/spanish_africa_events.txt iberia_events/spanish_events.txt
iberia_events/spanish_new_world_events.txt iberia_events/philippines_events.txt
india_events/india_nationalism_events.txt india_events/princely_state_creation.txt
india_events/sikh_empire.txt
japan_events/ep2_ezo_republic.txt japan_events/ep2_imperial_events.txt
japan_events/ep2_japan_events.txt japan_events/ep2_japan_events_03.txt
japan_events/ep2_japan_political_events.txt japan_events/ep2_shogunate_events.txt
japan_events/ep2_japan_earthquake_events.txt japan_events/japan_religion_events.txt
japan_events/ryukyu_rivalry_events.txt
tech_events/military_tech_events.txt tech_events/naval_tech_events.txt
bic_breakup.txt dei_breakup.txt spanish_flu_events.txt
"""
# single events
EVENTS = """
# Empress of India and the theosophists
india_events.1 india_events.10 india_events.12 india_events.13 india_events.14 india_events.15
india_events.16 india_events.17
"""

# ---------------------------------------------------------------- scripted effects (emptied)
SCRIPTED_EFFECTS = """
on_yearly_pulse_manila_cathedral_earthquake_effect   # 1850s Manila earthquake, fires from any date after 1851
on_game_started_after_lobby_jack_the_ripper_effect   # 1888
"""
