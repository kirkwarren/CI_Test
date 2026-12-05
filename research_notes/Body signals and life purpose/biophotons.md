# Biophotons / ultra-weak photon emission (UPE) from the human body and brain

Researcher notes, compiled 5 December 2026.

**How to read these notes**

- Status labels: **ESTABLISHED** (multiple independent labs, mechanism understood), **CONTESTED** (published but disputed, unreplicated, or methodologically challenged), **UNSUPPORTED** (no controlled evidence found, or evidence is negative).
- **Access caveat:** full-text fetching was blocked in this session (arxiv.org and pmc.ncbi.nlm.nih.gov did not resolve; they would need to be allowed in the session's network settings). Every finding below rests on search-result abstracts and excerpts, not on full-text reading. Numbers are as reported in those excerpts. Anything I could not confirm against a source is in a Gaps section.
- **Corrections to the brief:** (1) Tang & Dai 2014 is in *PLoS ONE*, not PNAS. (2) The 1999 rat-brain in vivo imaging paper is Kobayashi et al. (*Neurosci Res*); Isojima et al. is a separate 1995 hippocampal-slice paper in *NeuroReport*. (3) The Calgary critique of Casey et al. is now peer-reviewed (J Phys Chem Lett, July 2026), not just a preprint. (4) The main coherence critique is Cifra et al. 2015 (*J Luminescence*); the Salari-led critique I found is the 2016 PNAS letter on the redshift claim.

---

## 1. Physical origin of UPE, typical intensities and spectra, measurement methods and artefacts

### Takeaway
UPE is real and its origin is conventional chemistry: it is chemiluminescence from electronically excited species formed during oxidative metabolism and oxidative stress. It is extremely faint (roughly 10^-1 to 10^3 photons/s/cm2), so measurements are dominated by detector noise and stray light unless darkness is verified at the detector's dark-count level.

### Cited Findings
- **ESTABLISHED.** UPE is defined as "the chemiluminescence from biological systems where electronically excited species are formed during oxidative metabolic or oxidative stress processes" (Cifra & Pospíšil 2014, *J Photochem Photobiol B* 139:2-10). — [ASEP catalogue record](https://asep.lib.cas.cz/arl-cav/cs/detail-cav_un_epca-0436131-Ultraweak-photon-emission-from-biological-samples-De%EF%AC%81nition-mechanisms-properties-detection-and/?disprec=1)
- **ESTABLISHED.** Spectral range per the same review: near-UVA, visible and near-IR, about 350-1300 nm. Intensity: several hundreds (normal oxidative metabolism) to several thousands (oxidative stress) photons/s/cm2 at the upper end. — [ASEP catalogue record](https://asep.lib.cas.cz/arl-cav/cs/detail-cav_un_epca-0436131-Ultraweak-photon-emission-from-biological-samples-De%EF%AC%81nition-mechanisms-properties-detection-and/?disprec=1)
- **ESTABLISHED.** A general range of about 10^-1 to 10^3 photons/cm2/s across biological systems is cited by the Calgary group. — [Salari et al. 2026, arXiv 2603.26630v1](https://arxiv.org/html/2603.26630v1)
- **ESTABLISHED.** Human skin emission is below roughly 10^-15 W/cm2; in that imaging study participants were dark-adapted for 20 minutes before measurement (to let light-induced delayed luminescence decay). — [J Biomed Opt 16(9):096005, 2011](https://biomedicaloptics.spiedigitallibrary.org/journals/journal-of-biomedical-optics/volume-16/issue-09/096005/Spontaneous-ultraweak-photon-emission-imaging-of-oxidative-metabolic-processes-in/10.1117/1.3616135.full)
- **ESTABLISHED.** Detection uses low-noise photomultiplier tubes (PMTs; photon counting, no spatial information) and highly sensitive cooled CCD/EMCCD cameras (imaging, long exposures). — [ASEP catalogue record](https://asep.lib.cas.cz/arl-cav/cs/detail-cav_un_epca-0436131-Ultraweak-photon-emission-from-biological-samples-De%EF%AC%81nition-mechanisms-properties-detection-and/?disprec=1)
- **ESTABLISHED (mechanism test in brain tissue).** In rat brain slices, rotenone (mitochondrial electron-transport inhibitor) increased photon emission; the authors concluded the emission originates from mitochondrial respiratory-chain energy metabolism via reactive oxygen production. — [Kobayashi et al. 1999, Neurosci Res 34:103-113](https://pubmed.ncbi.nlm.nih.gov/10498336)
- **ESTABLISHED (mechanism test in plants).** In the 2025 Calgary imaging study, stressing plant leaves with injury and chemical agents changed UPE in a way the authors and press coverage describe as strong support for a reactive-oxygen-species origin. — [bioRxiv preprint of Salari et al. 2025](https://www.biorxiv.org/content/10.1101/2024.11.08.622743.full.pdf); [ScienceAlert](https://www.sciencealert.com/we-emit-a-visible-light-that-vanishes-when-we-die-says-surprising-new-study)
- **Artefact scale (key numbers).** In the Calgary group's own set-up, a capped PMT gave about 22 counts/s dark count; an empty dark tent gave about 27 counts/s (about 11 photons/cm2/s); a human forehead gave about 40 counts/s (about 41 photons/cm2/s; about 18 counts/s after dark subtraction). The net biological signal is therefore smaller than the detector's own noise floor. — [Salari et al. 2026, arXiv 2603.26630v2](https://arxiv.org/html/2603.26630v2)
- **Artefact scale (light leaks).** In the same work, background with optical leakage gave about 40,000 counts/s, and a 10 mm slit with room lights on gave about 25,000 counts/s; "relatively minor light leakage can produce photon detector counts similar to those attributed to brain-derived UPE." The authors state the only reliable check is whether the room reads at the PMT's dark-count level. — [Salari et al. 2026, J Phys Chem Lett 17(28):7811-7816 (PubMed)](https://pubmed.ncbi.nlm.nih.gov/42460881/); [arXiv v1](https://arxiv.org/html/2603.26630v1)
- **Spectral limitation.** Wavelengths below 600 nm are strongly attenuated by scalp and skull, and longer wavelengths fall largely outside the effective spectral sensitivity of the PMTs typically used. — [Salari et al. 2026 (PubMed)](https://pubmed.ncbi.nlm.nih.gov/42460881/)
- **Practical limitation.** A 2014 systematic review notes development of UPE-based diagnostic assays "remained limited due to difficulties and requirements of ultra-high sensitive photon counting systems." — [Ives et al. 2014, PLoS ONE](https://pmc.ncbi.nlm.nih.gov/articles/PMC3938423)

### Inferences
- UPE is thermodynamically and chemically ordinary: a side-product of oxidation chemistry, not a distinct "energy field". The word "biophoton" adds nothing physical beyond "photon emitted by a biochemical reaction".
- With net signals of tens of counts per second against a comparable dark count, any claimed effect of a few percent needs long integration, blinded conditions, and verified darkness. A study reporting tens of thousands of counts per second from a human head is, on its face, three orders of magnitude outside the expected range.
- Because the signal is integrated over seconds to minutes and over square centimetres, UPE as currently measured has a very low information rate. That alone constrains what it could reveal about a person.

### Gaps
- I could not fetch the Cifra & Pospíšil 2014 full text, so I cannot quote its specific assignments of emitters (triplet excited carbonyls in the blue-green, singlet oxygen dimol emission in the red at about 634/703 nm and monomol at about 1270 nm, excited pigments). This attribution is standard in the field and I believe it is in that review (DOI from memory: 10.1016/j.jphotobiol.2014.02.009), but it is unverified here.
- No source retrieved gives a clean hand-specific photons/cm2/s figure from the Leiden/Van Wijk PMT studies.
- I found no quantitative source on the decay time of delayed luminescence in human skin after light exposure; the 20-minute dark adaptation figure is one study's protocol, not a validated standard.

---

## 2. Human body findings: diurnal rhythm, oxidative stress, disease, age, meditation

### Takeaway
Whole-body and skin UPE in humans is established as a real, imageable signal that varies with time of day and with oxidative state. Every specific human claim beyond that rests on small, mostly single-group studies, and the meditation findings come from one research network with no independent replication found.

### Cited Findings
- **ESTABLISHED (phenomenon) / small sample.** Kobayashi, Kikuchi & Okamura 2009 imaged the upper bodies of 5 healthy male volunteers with a cryogenic CCD camera. Emission was weak in the morning, peaked in late afternoon (about 16:00), and stayed low at night. — [PLoS ONE 2009, PubMed](https://pubmed.ncbi.nlm.nih.gov/19606225/); [full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC2707605/)
- Same study: no significant correlation between photon intensity and skin temperature (so not thermal radiation); emission was negatively correlated with cortisol (p<0.002; 5 volunteers). — [PMC2707605](https://pmc.ncbi.nlm.nih.gov/articles/PMC2707605/)
- Limitation noted in contemporaneous coverage: with five male volunteers it is unclear whether the distribution applies across people, ethnic groups or sexes. — [National Geographic](https://www.nationalgeographic.com/science/article/photographing-the-glow-of-the-human-body)
- **CONTESTED (as a health assay).** Ives et al. 2014 systematic review: 1,315 records screened, 56 human studies included: 1 randomised controlled trial, 27 controlled clinical trials, 28 observational/descriptive. No prior systematic reviews or meta-analyses existed. The authors rated quality as "good" but acknowledged no validated tool exists for appraising this kind of study. — [Ives et al. 2014, PLoS ONE, doi:10.1371/journal.pone.0087401](https://pmc.ncbi.nlm.nih.gov/articles/PMC3938423)
- Ives et al. report that some disease groups (diabetes and carcinomas are named in the retrieved excerpt) showed higher emission than healthy controls, and frame UPE as a tool for examining oxygen-dependent radical damage. — [Ives et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC3938423)
- **Source-quality flag.** Eduard Van Wijk, the most prolific author of human UPE studies, is a co-author of the Ives review, so the "good quality" rating is not independent of the literature it appraises. — [Ives et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC3938423)
- **CONTESTED / unreplicated.** Van Wijk meditation studies: 60 healthy men (20 Transcendental Meditation practitioners, 20 other-meditation practitioners, 20 controls), 12 body sites measured; mean overall UPE reported as 30% lower in the TM group and 20% lower in the other-meditation group than controls (2008). An earlier report gives 27% and 17%. Authors interpret this as meditation lowering free-radical activity. — [Ives et al. 2014, table](https://pmc.ncbi.nlm.nih.gov/articles/PMC3938423/table/pone-0087401-t004); summary via a TM advocacy site (non-neutral): [truthabouttm.org](https://truthabouttm.org/TMResearch/NewStudies/FreeRadicals)
- **CONTESTED / weak design.** Dyer et al. 2026 (*Frontiers in Psychology*, Van Wijk co-author) is an uncontrolled feasibility study measuring UPE alongside heart rate, skin conductance, EEG and infrared temperature during meditation and breathwork. Retrieved excerpts report a significant infrared (temperature) change at the nose (p = .003) and "nearly opposite" effects of meditation versus breathwork; no clear UPE-specific effect was visible in the excerpts. — [Frontiers in Psychology 2026](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2026.1623301/full)
- **Small pilot.** A 2009 randomised placebo-controlled pilot reported lower photon emission after one week of Rhodiola versus placebo (p = 0.027). — [PubMed 19170145](https://pubmed.ncbi.nlm.nih.gov/19170145/)
- **ESTABLISHED (animal, small n).** Salari et al. 2025 (*J Phys Chem Lett*, University of Calgary / NRC Canada) imaged 4 immobilised mice for one hour alive and one hour after euthanasia, holding body temperature constant. UPE dropped significantly after death; living emission came mainly from skin, with residual post-mortem emission most likely from the liver. Authors propose UPE as label-free "vitality" imaging; the lead author cautioned it is not yet at the application stage. — [bioRxiv preprint](https://www.biorxiv.org/content/10.1101/2024.11.08.622743.full.pdf); [CTV News](https://www.ctvnews.ca/sci-tech/article/light-emitted-by-living-things-fades-quickly-after-death-images-captured-by-canadian-scientists-show/); [ScienceAlert](https://www.sciencealert.com/we-emit-a-visible-light-that-vanishes-when-we-die-says-surprising-new-study); journal DOI 10.1021/acs.jpclett.4c03546

### Inferences
- The mouse result is exactly what the oxidative-metabolism account predicts: stop perfusion and oxygen delivery, and oxidative chemiluminescence falls. It does not imply a "life force"; press headlines ("a light that vanishes when we die") overstate it.
- The diurnal rhythm and the cortisol correlation show UPE tracks global metabolic/redox state. Nothing in the human literature shows it resolving anything finer than that.
- The meditation findings are cross-sectional comparisons of self-selected groups (20 per arm, all male). Differences in age, diet, skin pigmentation, smoking, sun exposure or skin care could produce a 20-30% difference. They cannot show that meditation causes lower UPE, and certainly not that UPE reads mental state.
- I found no independent (non-Van Wijk-network) replication of the meditation result.

### Gaps
- I did not find a study that directly tests age versus UPE with adequate sample size; the brief's "age" link is unverified here.
- The Ives review's full disease tables were not retrievable, so I cannot list effect sizes or sample sizes per condition.
- No meta-analysis of human UPE exists that I could find, as of December 2026.
- Whether the Kobayashi 2009 diurnal pattern has been independently replicated with imaging in a larger, mixed-sex sample: not found.

---

## 3. Brain findings: tissue UPE, glutamate, waveguide hypothesis, opsins, redshift claim, detection through the skull

### Takeaway
UPE from exposed brain tissue and brain slices is established and tracks oxidative metabolism. Everything beyond that is contested or unsupported: axonal light-guiding is a simulation-based hypothesis, the "intelligence redshift" claim drew a published rebuttal, and the 2025 claim of reading brain UPE through the human skull was directly challenged in a peer-reviewed 2026 paper that attributes the signal to light leakage.

### Cited Findings

**Tissue-level emission**
- **ESTABLISHED.** Isojima et al. 1995, "Ultraweak biochemiluminescence detected from rat hippocampal slices," *NeuroReport* 6:658-660 (bibliographic details as cited in later literature). — [search record via Kobayashi 1999 entry](https://pubmed.ncbi.nlm.nih.gov/10498336)
- **ESTABLISHED.** Kobayashi et al. 1999: first two-dimensional in vivo imaging of UPE from an exposed rat brain; emission correlated with cerebral energy metabolism and oxidative stress, traced to mitochondrial respiratory-chain ROS (rotenone experiment above). — [Neurosci Res 34:103-113, PubMed](https://pubmed.ncbi.nlm.nih.gov/10498336)
- A related paper title in the literature, "Activity-Dependent Neural Tissue Oxidation Emits Intrinsic Ultraweak Photons", states the conventional interpretation: activity raises oxidation, which raises emission. — [index record](https://ouci.dntb.gov.ua/works/4YG0qBQ9)

**Glutamate-induced emission (Dai lab)**
- **CONTESTED interpretation.** Tang & Dai 2014 (*PLoS ONE*, not PNAS) imaged mouse coronal brain slices in vitro: glutamate applied to the hippocampal dentate gyrus increased "biophotonic activities" in its projection areas, which the authors read as biophotonic transmission along axons and circuits. — [PLoS ONE 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC3893221)
- The glutamate concentration used in this line of work was 50 mM (per the authors' own reply to critics). — [Wang et al. reply, PNAS 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5035869)
- **Critique.** Salari, Bókkon, Ghobadi, Scholkmann & Tuszynski argue that glutamate-induced NMDA-receptor activation and NADPH oxidase activity cause ROS overproduction, which itself increases photon emission; that is, an oxidative/excitotoxic explanation rather than signal transmission. — [PNAS 2016;113(38):E5540-E5541](https://pmc.ncbi.nlm.nih.gov/articles/PMC5035900)

**Species "redshift" claim**
- **CONTESTED / unreplicated.** Wang et al. 2016 (*PNAS*) reported that glutamate-induced emission from brain slices shifts toward longer wavelengths across bullfrog, mouse, chicken, pig, monkey and human, reaching about 865 nm in human tissue, and titled the paper "Human high intelligence is involved in spectral redshift of biophotonic activities in the brain." — [PNAS 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC4978290)
- Published rebuttal title: "Correlation does not automatically imply causation." — [Salari et al., PNAS 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5035900); news coverage of the dispute: [The Scientist](https://www.the-scientist.com/do-brighter-species-brains-emit-redder-light-32768)
- The authors' reply concedes that spectral features in functional circuits linked to intelligence "still need study." — [Wang et al. reply](https://pmc.ncbi.nlm.nih.gov/articles/PMC5035869)

**Axons as optical waveguides**
- **CONTESTED (theory only).** Kumar, Boone, Tuszyński, Barclay & Simon 2016 (*Sci Rep* 6:36508) used numerical electromagnetic simulations to argue myelinated axons could guide light, because myelin has a higher refractive index than the axon interior and the interstitial fluid. The paper is a modelling proposal that calls for in vivo and in vitro tests; it also speculates about photon-mediated entanglement. — [Scientific Reports](https://www.nature.com/articles/srep36508); follow-up review framing it as a hypothesis to test: [Zarkeshian et al., arXiv 1708.08887](https://arxiv.org/pdf/1708.08887)
- **CONTESTED (indirect, tiny sample).** Zangari et al. 2021 (*Sci Rep*): photons inferred at nodes of Ranvier via silver-ion photoreduction during electrically induced activity, in 6 stimulated rat sciatic nerves versus 8 control segments. The method detects silver deposits, not light directly. — [Sci Rep 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC7862265)
- A 2019 review of quantum effects in the brain describes neural biophoton signalling as a suggestion and points to a single experimental study in which nerve conduction of biophotons was blocked by a conduction-block anaesthetic. — [arXiv 1910.08423](https://arxiv.org/pdf/1910.08423)
- The supporting experimental paper usually cited is Sun, Wang & Dai 2010 (*Photochem Photobiol Sci*), "Biophotons as neural communication signals demonstrated by in situ biophoton autography." — [Springer PDF](https://link.springer.com/content/pdf/10.1039/b9pp00125e.pdf)

**Opsins in brain (candidate receivers)**
- **ESTABLISHED (expression) / UNSUPPORTED (as UPE receivers).** Mammalian OPN5 (neuropsin) can function as a high-sensitivity photosensor and is expressed in mouse and marmoset preoptic hypothalamus; OPN3 (encephalopsin) is widely expressed in neural tissue but its mammalian function was described as unknown. — [Yamashita et al. 2014, J Biol Chem](https://pmc.ncbi.nlm.nih.gov/articles/PMC3924266); [Buhr et al. 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4620855); [2022 review of neuropsin](https://pubmed.ncbi.nlm.nih.gov/34952723/); [2025 review, Eye and Vision](https://link.springer.com/article/10.1186/s40662-025-00467-9)
- None of the opsin sources retrieved discusses, let alone demonstrates, detection of endogenous UPE. — [2025 review, Eye and Vision](https://link.springer.com/article/10.1186/s40662-025-00467-9)

**Through-the-skull claims in humans**
- **CONTESTED.** Casey, DiBerardino, Bonzanni, Rouleau & Murugan 2025 (*iScience* 28(3), published 12 Feb 2025): 20 participants in a darkened room wearing EEG caps, with PMTs positioned near occipital and temporal regions. Authors report head-derived signals distinguishable from background in spectral and entropic properties, task-dependent changes, and a correlation between occipital photon counts and alpha rhythm in the eyes-closed condition only. Self-described proof of concept. — [iScience 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC11927727); [Scientific American](https://www.scientificamerican.com/article/your-brain-is-glowing-and-scientists-cant-figure-out-why); [PsyPost](https://www.psypost.org/fascinating-new-neuroscience-study-shows-the-brain-emits-light-through-the-skull/)
- A companion methods paper followed in December 2025 (*STAR Protocols*, DOI 10.1016/j.xpro.2025.104223). — [record](https://vivo.weill.cornell.edu/display/pubid41351838)
- **Direct challenge, peer-reviewed.** Salari, Seshan, Rishabh, Oblak & Simon, "Revisiting Claims of Extracranial Biophoton Detection from the Human Brain," *J Phys Chem Lett* 17(28):7811-7816, 16 July 2026. Casey et al. reported about 25-35 kcounts/s; under verified darkness the Calgary group's head signal was about three orders of magnitude lower; the reported large signals "can be explained by background light contamination." — [PubMed](https://pubmed.ncbi.nlm.nih.gov/42460881/); [arXiv v2](https://arxiv.org/html/2603.26630v2); [bioRxiv](https://www.biorxiv.org/content/10.64898/2026.03.27.714599v1.full.pdf)
- Same paper: even in background-free conditions, head UPE measured with PMTs "is likely to be dominated by emission from the scalp rather than from the brain." In their leakage test the count with a head present was lower than background-with-leakage (the head shadows stray light), meaning head-versus-no-head differences can arise from occlusion. — [PubMed](https://pubmed.ncbi.nlm.nih.gov/42460881/)
- The critique states the methodology in Casey 2025, the STAR Protocols paper and the earlier Persinger-group work does "not adequately meet" the requirements for such measurements. — [arXiv v1](https://arxiv.org/html/2603.26630v1)
- **CONTESTED / low credibility.** Dotta, Saroka & Persinger 2012 (*Neurosci Lett*): "Increased photon emission from the head while imagining light in the dark is correlated with changes in electroencephalographic power: support for Bókkon's biophoton hypothesis." An excerpt from the paper reports a correlation of r = 0.13 described as significant. — [ResearchGate record](https://www.researchgate.net/publication/221840866_Increased_photon_emission_from_the_head_while_imagining_light_in_the_dark_is_correlated_with_changes_in_electroencephalographic_power_Support_for_Bokkon's_Biophoton_Hypothesis)
- Persinger-group follow-ups include claims of photon emission from chemically fixed post-mortem human brains coupled to geomagnetic activity, published by SCIRP (Scientific Research Publishing, widely regarded as a low-quality/predatory publisher). — [SCIRP paper](https://www.scirp.org/journal/paperinformation?paperid=66865)
- A critical commentary on the group's experiments exists, though in a fringe venue. — [Journal of Nonlocality](https://journals.sfu.ca/jnonlocality/index.php/jnonlocality/article/view/32)
- Persinger's best-known other claim (weak magnetic fields inducing a "sensed presence") failed a more stringent replication at Uppsala University. — [Psi Encyclopedia entry](https://psi-encyclopedia.spr.ac.uk/sites/default/files/ebook/article/persinger_michael-580.pdf)
- A 2026 non-peer-reviewed review lists barriers to neural UPE applications: low photon flux, limited temporal and spectral resolution, difficulty localising deep-tissue signals, heterogeneous protocols, and incomplete source attribution. — [Preprints.org 202605.0921](https://www.preprints.org/manuscript/202605.0921)

### Inferences
- 50 mM glutamate is far above physiological extracellular concentrations and is excitotoxic, so an oxidative-burst explanation for the Dai-lab emission increases is more parsimonious than photonic signalling. The redshift paper inherits this problem and adds a cross-species confound (tissue source, post-mortem interval, pigment and lipid composition), with one unreplicated lab as the sole source.
- The waveguide idea has no direct demonstration of endogenous photons propagating along an axon and being received by another cell in a way that alters its function. It remains a hypothesis ten years after publication.
- As of December 2026 there is no uncontested detection of brain-originating UPE through the intact human skull. The only eyes-closed/alpha correlation in Casey 2025 could, if the signal is stray light or scalp emission, reflect posture, eyelid, blood-flow or occlusion changes.
- The Calgary group is a useful arbiter because it is not hostile to the field: Christoph Simon co-authored the 2016 waveguide proposal and the 2025 live/dead mouse imaging, and still concluded the human extracranial claims do not hold.

### Gaps
- I could not read Casey et al.'s full methods (PMT model, distances, effect sizes, p-values, light-leak controls), nor find a published response by Casey/Murugan to the 2026 critique. Whether one exists is unknown.
- Zangari et al. 2018 (node of Ranvier as infrared "nano-antenna", *Sci Rep*) was named in the brief; I found only the 2021 paper and could not verify the 2018 one.
- No independent replication was found for: Tang & Dai 2014, Wang et al. 2016, Zangari 2021, or Dotta 2012.
- A claim in the 2026 literature that in vivo rat brain UPE dynamics correlate with theta EEG activity is second-hand; I could not trace it to a primary paper.
- I could not verify the full text of the PNAS critique letter beyond the ROS argument.

---

## 4. Does UPE carry information between cells, or correlate with mental content, traits or motivation?

### Takeaway
No. I found no controlled evidence that UPE transmits functional information between cells in an intact organism, and none that it correlates with specific thoughts, personality traits, motivation or anything resembling "life purpose". All replicated correlates are with global oxidative/metabolic rate.

### Cited Findings
- **CONTESTED.** Scholkmann, Fels & Cifra 2013 (*Am J Transl Res*) review non-chemical, non-contact cell-to-cell communication, listing three candidate physical channels (sound, electric current, electromagnetic radiation) and surveying work from Gurwitsch to Popp. Later reviews citing it stress that any such signal must be distinguished from ambient "biological noise". — [Scholkmann et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC3786266); [Frontiers in Physiology 2024 review](https://frontiersin.org/journals/physiology/articles/10.3389/fphys.2024.1348915/text)
- A 2013 critique by Kučera & Cifra characterises light-based cellular signalling as either a paradox or not naturally accomplishable (signal-to-noise argument), as summarised in the 2024 review. — [Frontiers in Physiology 2024](https://frontiersin.org/journals/physiology/articles/10.3389/fphys.2024.1348915/text)
- The 2024 review calls the field's history "long yet tattered" and says Popp's broader vision "is yet to be fully realised experimentally." — [Frontiers in Physiology 2024](https://frontiersin.org/journals/physiology/articles/10.3389/fphys.2024.1348915/text); see also [Mould et al. 2024, "Ultra weak photon emission—a brief review"](https://pmc.ncbi.nlm.nih.gov/articles/PMC10899412/)
- A 2014 review says experimental evidence and "theoretical speculation" have "suggested" a "potential role" for biophotons in neural signalling: hedged language, from the lab making the claim. — [Tang & Dai 2014 review, PubMed](https://pubmed.ncbi.nlm.nih.gov/24461927/)
- **Nearest thing to a psychological correlate (CONTESTED, and not actually UPE).** A December 2025 study in *Bioengineering* (MDPI) titled as a UPE biomarker validation reported that the device's "stress" index predicted GAD-7 anxiety scores (b = 1.82, p < 0.001) but not pain ratings (b = -0.03, p = 0.84) in cannabis-treated chronic neuropathic pain patients. The instrument was a Bio-Well gas-discharge (GDV/Kirlian-type) device, not a photon counter. — [Bioengineering 2025](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12729612/)
- The Casey 2025 result is a correlation with a global EEG rhythm (alpha, eyes closed), not with any mental content, and is disputed on measurement grounds. — [iScience 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC11927727); [Salari et al. 2026](https://pubmed.ncbi.nlm.nih.gov/42460881/)
- The Dotta 2012 "imagining light" result is the only claim I found tying head photon counts to a specific mental act; r = 0.13, single lab, methodology rejected by the 2026 critique. — [ResearchGate record](https://www.researchgate.net/publication/221840866_Increased_photon_emission_from_the_head_while_imagining_light_in_the_dark_is_correlated_with_changes_in_electroencephalographic_power_Support_for_Bokkon's_Biophoton_Hypothesis); [arXiv v1](https://arxiv.org/html/2603.26630v1)

### Inferences
- The Bio-Well study is a category error relevant to the claim under evaluation: a corona-discharge image driven by an applied high-voltage field (and sensitive to skin moisture) is being labelled "UPE". Anxiety changes sweating, so a sweat-sensitive fingertip measure correlating with anxiety needs no photonic explanation. Marketing that cites "biophoton science" for such devices conflates two unrelated phenomena.
- Even granting every positive finding, the chain "UPE reflects oxidative state, oxidative state shifts with arousal/stress" gets at most to a crude, non-specific arousal index, which heart rate, skin conductance or cortisol already provide far more cheaply and reliably.
- A trait such as "life purpose" has no plausible mapping onto a scalar skin-oxidation signal. No study found even attempts this. The claim is **UNSUPPORTED**.

### Gaps
- No study found that measured true UPE (photon counting in verified darkness) against a validated psychological instrument with blinding and pre-registration.
- I could not confirm the Kučera & Cifra 2013 argument from its primary text; it is reported second-hand.
- "Quantum" claims (entanglement, coherence in the body carrying personal information) have no experimental literature to assess beyond the coherence debate in section 5.

---

## 5. Historical claims: Gurwitsch's mitogenetic radiation and Popp's coherence

### Takeaway
Gurwitsch's "mitogenetic radiation" (1920s) failed careful replication in the 1930s and was labelled pathological science, although some authors argue it was abandoned rather than refuted. Popp's claim that biophotons are coherent (laser-like) or in squeezed quantum states has no reliable experimental support according to the field's own critical review.

### Cited Findings
- **Gurwitsch (CONTESTED, historically discredited).** Gurwitsch proposed in the 1920s that dividing cells (onion roots) emit very weak UV that stimulates mitosis in neighbouring cells without chemical contact. — [Volodyaev & Beloussov 2015, Frontiers in Physiology](https://www.frontiersin.org/journals/physiology/articles/10.3389/fphys.2015.00241/full)
- Hollaender & Claus published "An experimental study of the problem of mitogenetic radiation" as National Research Council Bulletin No. 100 (Washington, 1937). — [WorldCat record](https://search.worldcat.org/oclc/1378610917)
- A 1967 *Nature* commentary cites this among careful negative work: nobody in Britain or the US could stimulate cell division with weak UV or detect radiation from dividing cells with photoelectric or biological detectors, and research there largely stopped. — [Nature 216:169 (1967)](https://www.nature.com/articles/216169a0.pdf)
- Irving Langmuir cited mitogenetic rays as an example of "pathological science". — [Wikipedia: Alexander Gurwitsch](https://en.wikipedia.org/wiki/Alexander_Gurwitsch)
- **Dissenting view.** Volodyaev & Beloussov 2015 argue fewer than 20 "disproving" works existed against a much larger positive literature, that the effect was never refuted "as a phenomenon", that the UV component of UPE is real but its biological effects are hard to reproduce, and that progress requires re-examining both positive and negative studies for reproducibility. — [Frontiers in Physiology 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4561347)
- **Popp coherence (UNSUPPORTED).** Cifra, Brouder, Nerudová & Kučera 2015 (*J Luminescence* 164:38-51) reviewed claims of coherence and squeezed states: "while the phenomenon of UPE from biological systems can be considered experimentally well established, no reliable evidence for the coherence or nonclassicality of UPE was actually achieved up to now." — [arXiv 1502.07316](https://arxiv.org/pdf/1502.07316); [CTU repository record](https://dspace.cvut.cz/handle/10467/81607)
- The same review notes the generating mechanisms of UPE are fairly well elucidated while statistical properties remain disputed. — [arXiv 1502.07316](https://arxiv.org/pdf/1502.07316)
- Secondary summaries describe Popp's coherence claims as criticised for lack of scientific rigour. — [Wikipedia: Biophoton](https://en.wikipedia.org/wiki/Biophoton)

### Inferences
- The core problem with photocount-statistics arguments for coherence: at these intensities, a Poisson count distribution is expected from both a coherent source and a weak chaotic (thermal-like) source measured over times much longer than its coherence time. Poisson statistics therefore cannot distinguish them. (This is my understanding of the Cifra et al. argument; I could not verify the wording from full text.)
- "Coherent biophoton field" language in wellness marketing descends from Popp's unconfirmed interpretation, not from the established chemistry in section 1.

### Gaps
- I did not find a "Salari et al. 2015" paper specifically critiquing coherence; the relevant critiques found are Cifra et al. 2015 (coherence) and Salari et al. 2016 (PNAS letter on redshift). The brief's citation may be a conflation.
- Full text of Hollaender & Claus 1937 was not accessible, so its methods are known only through the 1967 commentary.
- No modern, pre-registered replication attempt of the Gurwitsch onion-root effect was found.

---

## 6. Commercial "biophoton", "bioresonance" and GDV/Kirlian devices

### Takeaway
None has credible validation. Bioresonance is rejected by cancer-centre evidence summaries and advertising regulators and was the subject of Australian regulatory cancellations; GDV/Kirlian-type devices measure a corona discharge that depends on moisture and device electronics, and I found no systematic review supporting their diagnostic validity.

### Cited Findings
- **UNSUPPORTED.** Memorial Sloan Kettering: bioresonance therapies are based on unproven theories; clinical trials show bioresonance therapy and electrodermal testing do not succeed in diagnosing allergies. — [MSKCC](https://www.mskcc.org/cancer-care/integrative-medicine/herbs/bioresonance-therapy)
- UK Advertising Standards Authority guidance: efficacy claims for bioresonance therapy have not been supported by evidence. — [ASA advice](https://asa.org.uk/advice-online/bioresonance-therapy.html)
- Australia: the TGA reviewed products making bioresonance and biofeedback claims; Neurotech International's Mente device was cancelled from the register effective 24 February 2020 after the company could not show it met the essential principles, and a Rayonex biofeedback system was also cancelled. — [company announcement](https://marketscreener.com/quote/stock/NEUROTECH-INTERNATIONAL-L-31423454/news/Neurotech-International-Limited-Announces-Cancellation-of-Mente-Device-from-Australian-TGA-Register-34012904); [TGA cancellations database](https://www.tga.gov.au/safety/compliance-and-enforcement/compliance-actions-and-outcomes/cancellations/medical-device-and-ivd-cancellations-artg)
- A guest post on Edzard Ernst's blog reports that Australia cancelled all bioresonance devices following a 2019 TGA warning and evidence review, and calls bioresonance not biologically plausible, not of proven effectiveness and potentially harmful. Secondary source; advocacy group author. — [edzardernst.com](https://edzardernst.com/2020/05/australia-cancels-all-bioresonance-devices/)
- The Healy "frequency" device holds FDA clearance (not approval); clearance does not establish effectiveness, and CE marking concerns safety certification only. — [McGill Office for Science and Society](https://www.mcgill.ca/oss/article/critical-thinking-pseudoscience/healy-old-woo-new-clothes)
- Mixed/limited trial evidence: Healthline notes mostly negative or mixed controlled studies for allergy, plus one positive 2014 smoking-cessation study, and describes the evidence as limited. — [Healthline](https://www.healthline.com/health/bioresonance)
- **GDV / Kirlian (UNSUPPORTED as diagnostics).** GDV (gas discharge visualisation, also "electrophotonic imaging"; Bio-Well is the current consumer product) was developed by Konstantin Korotkov as a variant of Kirlian photography. — [Wikipedia: Kirlian photography](https://en.wikipedia.org/wiki/Kirlian_photography)
- Proponent papers claim GDV captures "physiological and psychoemotional status"; these are authors' assertions, not independent validation. — [Kostyuk et al. 2011](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3124241/)
- Engineering critique: a central problem for GDV diagnostics is that image features depend on the electrical characteristics of the device; comparative studies against conventional diagnosis are still needed. — [2022 Ukrainian study](https://zbw.eu/econis-archiv/bitstream/11159/12773/1/1824428065_0.pdf)
- A GDV-related patent itself concedes the glow changes with "numerous sometimes uncontrollable factors like ambient temperature or humidity", and with perspiration. — [US patent 9,289,152](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9289152)
- A psychophysiology review says the use of Kirlian/GDV as diagnostic or imaging alternatives "may be clinically debatable". — [PMC3099101](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3099101/)

### Inferences
- GDV does not measure UPE at all. It images an electrically driven air-plasma discharge around a fingertip. Calling its output "biophotons" (as the 2025 *Bioengineering* paper does) borrows legitimacy from unrelated physics.
- Bioresonance devices measure skin electrical resistance or nothing identifiable; none measures photon emission. "Biophoton therapy" products therefore have no connection to the laboratory UPE literature, which itself requires cooled detectors in verified darkness and still yields only tens of counts per second.
- No consumer device could plausibly detect true UPE: the Calgary data show that even laboratory PMTs in a dark tent sit at the noise floor.

### Gaps
- I found no formal systematic review or meta-analysis of GDV/electrophotonic imaging diagnostic accuracy; absence of such a review is itself informative but should be stated as "not found", not "does not exist".
- I found no specific FDA warning letter or FTC action naming a "biophoton" or GDV device in this search; such actions may exist but are unverified here.
- I could not confirm the TGA's own wording on a blanket bioresonance cancellation; the "all devices cancelled" statement comes from an advocacy source.
- No Cochrane review of bioresonance was located.

---

## 7. What experiment would be needed to show UPE tracks a psychological variable?

### Takeaway
No such experiment has been done. It would need verified darkness at detector dark-count level, source attribution (scalp versus brain versus stray light), blinding, pre-registration, a comparison against cheap conventional physiological measures, and independent replication. Showing a link to a trait like "life purpose" would additionally require out-of-sample prediction that beats those conventional measures.

### Cited Findings
- Requirement 1, darkness verification: "the only reliable check is whether the room reads at the PMT's dark-count level"; minor leaks produce tens of thousands of counts/s versus a true head signal of tens. — [Salari et al. 2026, arXiv v1](https://arxiv.org/html/2603.26630v1); [PubMed](https://pubmed.ncbi.nlm.nih.gov/42460881/)
- Requirement 2, source attribution: scalp emission likely dominates brain emission with PMTs; wavelengths under 600 nm are blocked by scalp and skull, and PMTs are insensitive at the longer wavelengths that could pass. — [Salari et al. 2026](https://pubmed.ncbi.nlm.nih.gov/42460881/)
- Requirement 3, occlusion control: a head in the field of view lowers stray-light counts, so "head present versus absent" contrasts are confounded. — [Salari et al. 2026](https://pubmed.ncbi.nlm.nih.gov/42460881/)
- Requirement 4, delayed-luminescence control: dark adaptation before measurement (20 minutes in one imaging protocol). — [J Biomed Opt 2011](https://biomedicaloptics.spiedigitallibrary.org/journals/journal-of-biomedical-optics/volume-16/issue-09/096005/Spontaneous-ultraweak-photon-emission-imaging-of-oxidative-metabolic-processes-in/10.1117/1.3616135.full)
- Requirement 5, known confounds to control: time of day (diurnal rhythm) and cortisol. — [Kobayashi et al. 2009](https://pmc.ncbi.nlm.nih.gov/articles/PMC2707605/)
- Requirement 6, standardisation: no validated appraisal tool or standard protocol exists for human UPE studies; protocols are heterogeneous. — [Ives et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC3938423); [Preprints.org 2026 review](https://www.preprints.org/manuscript/202605.0921)
- Proposed tests of the waveguide hypothesis (in vitro and in vivo light-guidance experiments) were laid out in 2016-2017 and, per the sources found, remain proposals. — [Kumar et al. 2016](https://www.nature.com/articles/srep36508); [arXiv 1708.08887](https://arxiv.org/pdf/1708.08887)

### Inferences
A minimally convincing design (my synthesis, not from a single source):
1. **Instrument validation.** Room and enclosure at capped-PMT dark count; phantom head (same size, temperature, reflectance, hair) as an occlusion control; sham sessions with the detector shuttered.
2. **Source attribution.** Near-infrared-sensitive detectors plus spectral filtering; compare scalp sites over brain against scalp-covered non-brain sites (for example, over muscle or bone elsewhere); if "brain" and non-brain skin behave the same, the signal is skin.
3. **Within-subject, randomised, blinded manipulation.** Alternate a psychological state (validated induction of stress, for example) with a control state in randomised blocks, at fixed time of day, analyst blind to condition.
4. **Mediation test.** Record skin temperature, skin blood flow, sweating/skin conductance, heart rate, cortisol and a lipid-peroxidation marker. Show UPE predicts the psychological variable after adjusting for these. If it does not, UPE is just a noisy proxy for oxidative/autonomic state.
5. **Statistics.** Pre-registered hypotheses and sample size; counts are tens per second, so power calculations must reflect Poisson noise; correct for multiple sites and frequency bands.
6. **Traits.** For a trait claim, train a model on one cohort and test prediction on a separate cohort, against a baseline of conventional physiology and demographics, with test-retest reliability reported first.
7. **Independent replication** by a lab with no stake, using its own apparatus.

- Applied to "life purpose": steps 6 and 7 have never been attempted, steps 1-2 are failed by the highest-profile human study to date, and the signal's information rate (a slowly varying scalar per skin patch) makes a rich trait read-out implausible in principle.

### Gaps
- No pre-registered human UPE study of any psychological variable was found.
- No published power analysis for human UPE psychological studies was found.
- I found no response from proponents setting out what result would falsify the signalling hypothesis.

---

## Summary table of claim status (for the report writer)

| Claim | Status | Replication |
|---|---|---|
| Living tissue emits ultra-weak light from oxidative chemistry (ROS, lipid peroxidation) | ESTABLISHED | Many labs, decades |
| Human skin UPE is imageable and shows a diurnal rhythm | ESTABLISHED as phenomenon | Key imaging study n = 5 males; larger imaging replication not found |
| UPE rises with oxidative stress and falls at death | ESTABLISHED | Mouse live/dead imaging n = 4; consistent with mechanism |
| UPE is a useful clinical health assay | CONTESTED | 56 small heterogeneous studies; no meta-analysis; reviewed by field insiders |
| Meditators have lower UPE | CONTESTED | One research network; 20 per group, all male; no independent replication found |
| Brain tissue emits UPE tied to metabolism | ESTABLISHED | Rat slices and exposed in vivo brain |
| Glutamate-induced emission shows photonic signal transmission | CONTESTED | One lab; 50 mM glutamate; ROS explanation published |
| Emission redshifts with species intelligence | CONTESTED | One lab; published rebuttal; unreplicated |
| Myelinated axons guide biophotons | CONTESTED (hypothesis) | Simulation only; one indirect n = 6 nerve study |
| Brain opsins detect endogenous UPE | UNSUPPORTED | Opsins exist; no evidence they receive UPE |
| Brain UPE detectable through human skull and tracks brain state | CONTESTED | Casey 2025 (n = 20) rebutted by peer-reviewed 2026 paper: light leakage, scalp dominance |
| Head photon emission increases when imagining light (Persinger lab) | CONTESTED, low credibility | r = 0.13; single lab with poor replication record |
| Biophotons are coherent / quantum (Popp) | UNSUPPORTED | Critical review: no reliable evidence |
| Mitogenetic radiation stimulates cell division (Gurwitsch) | CONTESTED, historically discredited | Failed 1930s replications; minority argue never refuted |
| UPE carries information between cells in vivo | UNSUPPORTED | No controlled demonstration found |
| UPE reveals specific thoughts, traits, motivation or life purpose | UNSUPPORTED | No study found |
| Bioresonance / GDV / "biophoton" consumer devices are valid | UNSUPPORTED | Negative evidence summaries; regulatory cancellations; devices do not measure UPE |
