% Synthetic laws from cases/c-laws.jsonl, hand-translated from each case's "input" (glue; the
% free-text inputs are rendered as facts). Subjects that no list names are subject/1 atoms.
subject(unnamed_subject).          % C-law-06: "a subject no list names"
subject(association_registration). % C-law-12: LGOA s11(4)(l), registration of associations (no sch item)

law(c_law_01). enacted_by(c_law_01, federation). regulates(c_law_01, "sch5.22").
law(c_law_02). enacted_by(c_law_02, province).   regulates(c_law_02, "sch6.15").
law(c_law_03). enacted_by(c_law_03, local).      regulates(c_law_03, "sch8.14").
law(c_law_04). enacted_by(c_law_04, province).   regulates(c_law_04, "sch5.22").
law(c_law_05). enacted_by(c_law_05, local).      regulates(c_law_05, "sch6.15").
               other_law(c_law_05, province, "sch6.15", conflicts).
law(c_law_06). enacted_by(c_law_06, province).   regulates(c_law_06, unnamed_subject).
law(c_law_07). enacted_by(c_law_07, province).   regulates(c_law_07, "sch7.16").
               other_law(c_law_07, federation, "sch7.16", conflicts).
law(c_law_08). enacted_by(c_law_08, local).      regulates(c_law_08, "sch9.15").
               other_law(c_law_08, province, "sch9.15", conflicts).
law(c_law_09). enacted_by(c_law_09, local).      regulates(c_law_09, "sch9.15").
               other_law(c_law_09, province, "sch9.15", no_conflict).
law(c_law_10). enacted_by(c_law_10, province).   regulates(c_law_10, "sch6.9").
               other_law(c_law_10, federation, "sch5.16", conflicts).
law(c_law_11). enacted_by(c_law_11, local).      regulates(c_law_11, "sch8.19"). regulates(c_law_11, "sch9.5").
               other_law(c_law_11, province, "sch9.5", conflicts).
law(c_law_12). enacted_by(c_law_12, local).      regulates(c_law_12, association_registration).
               via_function(c_law_12, "s11.4.l").
