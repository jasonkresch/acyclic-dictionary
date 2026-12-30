"""Rebuild all records. Requires Python 3.10+ and the original JSONL, in the supplied order."""
import collections, json, re, sys, hashlib
from pathlib import Path
from mapping import models
from kernel import kernel
HERE=Path(__file__).resolve().parent

# Negative decisions after inspecting the gloss rather than just the spelling.
triage={}
def dismiss(labels,category,reason):
    for k in labels.split():
        assert k not in triage
        triage[k]=(category,reason)

dismiss('line_s14 degree_s3 product_s2 addition_s1 third_s2 prime_s7 digit_s3 concentration_s5 angle_s3 order_s1 power_s1 aggregate_s2 imaginary_s2 factor_s1 kelvin_s2 pascal_s2 number_one_s1 direct_s11 direct_s13 define_s4','Sense mismatch','The mathematical association of the spelling belongs to a different use. The stated sense requires separate lexical or empirical content.')
dismiss('exist_s1 entity_s1 real_s4 fact_s1 truth_s1 certain_s1','Reference and existence','A quantified variable ranges over an assumed domain. This alone cannot express extant status, verification or what is known about a referent.')
dismiss('logical_s1 proof_s1 prove_s2 inference_s1 comparison_s1 cognition_s1 information_s1 concept_s1 computation_s1 mathematical_statement_s1 statement_s1 statistics_s1 language_s1','Reasoning and representation','A truth function or relation alone omits the reasoning, communication, procedure or field of study named in this sense.')
dismiss('order_s2 magnitude_s1 degree_s1 value_s1 quality_s2 quantity_s3 aggregate_s3 grade_s2 unit_s1 extent_s1 quantify_s2 relative_s3 relative_s4','Measures and scales','A number or scale symbol alone would leave the relevant magnitude, assignment, convention or act of measurement unexplained.')
dismiss('continuum_s1 continuity_s1 ordered_s1 continuing_s1 whole_s2 comparable_s1 contrary_s1 boundless_s1','Insufficient structure','No specific topology, order, comparison criterion or model of unity was identified that preserves this wording without further assumptions.')
dismiss('euclidean_geometry_s1 geometric_s1 pythagorean_s1','Geometry in context','The available metric operations do not identify an axiom system, design convention or historical association.')
dismiss('position_s1 position_s4 direct_s14','Spatial interpretation','A coordinate or straight path alone would omit the object, posture, direction or contextual conditions of this use.')
dismiss('predicate_s2 formal_s3 symbol_s1 rule_s1 rule_s3','Grammar and convention','Formal predication and mathematical rules do not determine the required grammar, social convention or use of symbols.')
dismiss('parity_s4 energy_s1 cross_section_s3','Physical interpretation','The observable, physical theory or substantive conditions cannot be recovered from a mathematical relation alone.')
dismiss('can_s2 case_s10 carton_s1 pot_s3 mug_s1 tub_s3 basin_s2','Container quantities','A content or capacity symbol would need both the vessel and a measuring convention. No independent numerical relation is given.')
dismiss('example_s1 normal_s2 basic_s3 special_s4 particular_s4 specific_s3','Contextual criterion','Typicality, specificity or a standard of comparison must be independently established for this reading.')
dismiss('continue_s3 become_s1 change_s12 begin_s2 end_s3 process_s6 subdivision_s2','Change and action','A bare transition or ordering omits the kind of process, its boundaries or the required change in the object.')

dismiss('nucleotide_s1 cell_s2 rna_s1 oxygen_s1 retrovirus_s1 water_s1 hydrogen_cyanide_s1 melanocyte-stimulating_hormone_s1 gene_s1 organ_s1 monocotyledones_s1 atomic_number_57_s1','Empirical identification','A count, component, temperature or structural pattern would not identify the substance or organism and preserve the biological or physical qualifications.')
dismiss('euro_s1 sparrow_unit_s1 great_pyramid_s1 saxon_s1 dodgson_s1 omar_khayyam_s1','Named referent','The cue is incidental to a particular object, institution, place or history. The kernel does not recover its identity.')
dismiss('formation_s1 farm_s1 government_s3 platoon_s1','Group or organization','Acting as a unit or occupying an organizational role does not itself give a mathematical unit of measure.')
dismiss('order_oleales_s1 order_lycopodiales_s1 genus_casuarina_s1 order_marattiales_s1 family_palmae_s1 myxomycetes_s1 order_gadiformes_s1','Taxonomic qualifications','An extension equality alone would omit descriptive, conditional or historically variable classification details.')
dismiss('moderately_s1 octane_rating_s1 visual_acuity_s1','Unspecified scale','The particular standard or measurement procedure is not fixed by the numerical kernel.')
dismiss('sextant_s2 radar_s1 wet-bulb_thermometer_s1 ram_s1 fagoting_s1 runway_s1 rail_s3 measuring_worm_s1','Incidental cue','Measurement or a geometric arrangement appears as a component, name or purpose without determining the object.')
dismiss('method_s1 reproduce_s1 associate_s6 determine_s1 rational_motive_s1','Procedure or judgement','The cue describes a possible basis, goal or method. Logical operations do not identify this act or judgement.')
dismiss('wave_mechanics_s1 periodic_table_s1 titration_s1', 'Domain method','A named theory, empirical procedure or scientific organizing principle requires further definitions and observations.')
dismiss("systeme_international_d'unites_s1",'Institutional convention','An enumeration of fundamental quantities would not identify the complete standards system.')
dismiss('lexeme_s1 word_s1 phrasal_verb_s1','Linguistic unit','The identity of a linguistic unit depends on speaker recognition, lexical conventions or grammatical behaviour beyond mathematical grouping.')

# Ordered cue routing. These are inspection queues, not semantic verdicts.
rules=[
 ('Mathematical cue',r'\b(?:mathematic\w*|logic\w*|digit|integer|algebra\w*|ratio|fraction\w*|atomic number|numerical|percent|quantity|calculation|geometr\w*|angles?|probability|linear|inverse|propositions?|quantif\w*|predicat\w*|square|circle|parallel|polar|binary|equations?|axiom\w*|equals?|equally|equivalent|inequality|measur\w*|coextensive|degrees?|units?)\b|\d+\.\d+','Check the sense, dimensions and domain-specific qualifications before proposing a formula.'),
 ('Taxonomic cue',r'\b(?:genus|genera|clade|suborder|subclass|species|subspecific|family|families|subfamily|classification\w*|taxonomic|taxa|taxon|subphylum|division|subdivision)\b','A class label or taxonomic rank alone would leave identification and classification facts open.'),
 ('Quantitative or relational cue',r'\b(?:all|none|first|last|second|third|fourth|seven|eight|nine|ten|one|two|three|four|five|six|pair|series|order|sets?|classes?|identical|smaller|greater|larger|most|least|highest|lowest|part|members?|both|same|different|distinct|contains?|includ\w*|sequence|earlier|later|time|relations?|numbers?|amount|length|per|before|after|rank\w*|above|below|distance)\b|\b\d{1,3}\b','The wording suggests a relation or quantity. Its contribution to the full sense remains unreviewed.'),
 ('Name or historical cue',r'\b(?:century|ancient|mythology|king|queen|war|battle|province|city|island|river|goddess|god)\b|\b\d{4}\b','Named referents, historical events or places require separate identification.'),
 ('Natural science cue',r'\b(?:animal|plant|tree|plants|herbs?|trees|flower\w*|fish|fishes|fungus|fungi|bird|insect|mammal|shrub\w*|mineral|chemical|acid|metal|element|vein|artery|tissue|blood|muscle|disease|cells?|virus|biology|physics|anatomy)\b','Domain identification and observations would have to be supplied or independently defined.')]
compiled=[(cat,re.compile(r,re.I),note) for cat,r,note in rules]

def classify(x):
    label=x['label']
    cues=[cat for cat,r,_ in compiled if r.search(x['spelling']+' '+x['english'])]
    if label in models:return dict(models[label],cues=cues)
    if label in triage:
        category,note=triage[label];review='triage'
    else:
        review='screen'
        if cues:category,note=next((k,n) for k,_,n in compiled if k==cues[0])
        elif x['spelling'][0].isupper(): category,note='Capitalized spelling','Capitalization suggests a name or abbreviation. Its reference needs checking.'
        else:category,note='Remaining '+x['pos']+' senses','No selected cue yielded a proposal. A separate semantic review could identify other candidates.'
        note='Screen only. '+note
    return dict(status='none',basis='none',formula='',requires=[],anchors=[],syntax='',reason=note,review=review,category=category,cues=cues)

def generate(source):
    rows=[json.loads(line) for line in Path(source).read_text().splitlines()]
    ids={x['id'] for x in rows};keys={x['label'] for x in rows}
    assert len(keys)==len(ids)==len(rows)==3403
    assert not set(triage)&set(models)
    assert (set(triage)|set(models))<=keys,(set(triage)|set(models))-keys
    return [dict(x,**classify(x)) for x in rows]

def count(rows,key):return dict(sorted(collections.Counter(x[key] for x in rows).items()))
def main():
    source=Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent/'input'/'starts.jsonl'
    rows=generate(source)
    out=HERE/'rows.jsonl'
    out.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows))
    (HERE/'kernel.json').write_text(json.dumps(kernel,ensure_ascii=False,indent=2)+'\n')
    report={'input_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'output_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'total':len(rows)}
    report.update({k:count(rows,k) for k in ['review','status','basis']})
    report['residual_by_review']={flag:count([x for x in rows if x['review']==flag],'category') for flag in ('triage','screen')}
    report['operator_ablation']={m['id']:count([x for x in rows if m['id'] in x['requires']],'status') for m in kernel}
    (HERE/'screening.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
