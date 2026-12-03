import fs from "node:fs/promises";
import path from "node:path";
import {pathToFileURL} from "node:url";
const workspace = path.resolve(import.meta.dirname, "..");
const runtime = process.env.MACROOPS_PRESENTATION_RUNTIME;
if (!runtime) throw new Error("Set MACROOPS_PRESENTATION_RUNTIME to the bundled node_modules directory.");
process.env.RUNTIME_NODE_MODULES ??= runtime;
const {Presentation, PresentationFile} = await import(pathToFileURL(path.join(runtime,"@oai/artifact-tool/dist/artifact_tool.mjs")));
const slides = [
  [
    "MacroOps AI",
    "Intelligent Fulfillment & Last-Mile Operations",
    [
      "Final internship project",
      "Historical synthetic snapshot · September 2026"
    ],
    "Introduce yourself. The internship schedule was September through November 30, 2026. This local delivery was assembled December 3."
  ],
  [
    "Operational context is scattered",
    "Teams need a common view of service performance.",
    [
      "Order status and warehouse records have different coverage.",
      "SLA metrics require a documented denominator.",
      "Shift handoff depends on visible case status and notes."
    ],
    "Explain the cost of searching separate sources without asserting measured delays."
  ],
  [
    "Three product objectives",
    "Make each number and recommendation traceable.",
    [
      "Reconcile operational KPIs across pandas and SQLite.",
      "Filter orders and capture case resolution.",
      "Answer supported questions with cited evidence."
    ],
    "Introduce the five P0 workflows and clarify that the scope is historical."
  ],
  [
    "The snapshot covers 100,000 orders",
    "Synthetic dataset · September 2026",
    [
      "97,449 delivered orders",
      "25,000 with picking and delivery records",
      "2,551 cancelled or failed orders"
    ],
    "The delivered cohort is the provisional denominator. Linked operational coverage is limited."
  ],
  [
    "One workspace for five P0 workflows",
    "Dashboard, SLA monitoring, exceptions and two assistants",
    [
      "Explore performance and filter an order cohort.",
      "Review exceptions and save resolution evidence.",
      "Ask for a definition or a read-only operational calculation."
    ],
    "The six navigation destinations organize five capabilities."
  ],
  [
    "How the system handles evidence",
    "The local snapshot feeds both the product and the assistants.",
    [
      "Raw manifest and validation",
      "Curated CSV and SQLite",
      "Streamlit views and read-only calculations",
      "Validated evidence selection or fallback"
    ],
    "Groq selects evidence IDs on supported requests. SQLite stores exception notes separately from original raw files. See research/figures/01_architecture.svg."
  ],
  [
    "The dashboard exposes its denominator",
    "Actual screenshot from the local workspace",
    [],
    "Point to 100,000 total and 97,449 delivered orders. Explain that all five reconciliation groups passed in the previous smoke test."
  ],
  [
    "SLA filters lead to actionable records",
    "September 2026 historical scope",
    [
      "ST009 and Delivered_Late yield 870 orders.",
      "CSV export keeps the selected filters.",
      "Exception Resolution preserves case IDs, status and notes."
    ],
    "Show a previously saved resolution, or use an isolated database for a write."
  ],
  [
    "Knowledge answers cite documentation",
    "SLA breach rate is defined over delivered orders.",
    [
      "Lexical retrieval from verified project passages.",
      "Approved SOP material is currently unavailable.",
      "The response mode is visible alongside source IDs."
    ],
    "Ask how the SLA breach rate is calculated. Explain the missing approved SOP in the inventory scenario."
  ],
  [
    "Copilot combines data and a definition",
    "How many orders were late at ST009?",
    [
      "870 Delivered_Late orders",
      "D1 identifies the operational calculation.",
      "S1 documents the cohort and the suggested check guides review."
    ],
    "The independent SQL query agrees. The evidence cannot establish why the store was late."
  ],
  [
    "Live and offline benchmarks completed 30/30",
    "93.33% automated accuracy (28/30) · 100% reviewed function (30/30)",
    [
      "100% extractive grounding (20/20 eligible answers)",
      "100% retrieval relevance (10/10 eligible candidates)",
      "75% provider success (15/20) · 1.147 s mean (15 live replies)"
    ],
    "The historical product regression passed 71 tests. Live Groq returned 15 evidence selections, five fallback replies and ten refusals. Citation relevance was 32/32. One fallback took 15.275 s. Automated accuracy is separate from reviewed function and provider success. Semantic hallucination remains unmeasured."
  ],
  [
    "Business value requires a pilot",
    "Observed feasibility and a measurable next experiment",
    [
      "Reviewers can see cohort rules with the numbers.",
      "Saved case notes support continuity across shifts.",
      "Measure paired task time and rework with authorized users."
    ],
    "No realized time savings, costs or production improvements were measured."
  ],
  [
    "Local release is documented",
    "Hosted operation depends on access and storage.",
    [
      "Restricted data needs approved provisioning.",
      "SQLite persistence across host restarts requires verification.",
      "GitHub and deployment need approval before publication."
    ],
    "The local repository was initialized. Sandbox permissions prevented staging. No hosted URL exists."
  ],
  [
    "Developer acceptance is recorded",
    "4.43/5 across seven task ratings from one developer",
    [
      "Six full passes, one qualified pass, zero failures.",
      "Existing case persistence survived refresh.",
      "Independent UAT and a new isolated write remain pending."
    ],
    "UAT-05 was an Unsupported procedure outcome. It cited the provisional absolute variance threshold strictly greater than ten units and disclosed the missing approved SOP. It was not a live LLM response."
  ],
  [
    "A verified local operations prototype",
    "71 historical product tests passed",
    [
      "Reviewed functional assessment reached 30/30.",
      "Git checkpoint, authorized hosting and Overleaf remain open.",
      "Stakeholder UAT and demo recording are still pending."
    ],
    "Developer acceptance supports demonstration preparation. It does not establish independent stakeholder satisfaction or production readiness. Use authorized data provisioning and prove SQLite persistence on the target host."
  ]
];
const deck = Presentation.create({slideSize:{width:1280,height:720}});
const pale="#e7f1f1", muted="#b3c8ca", teal="#48e2c3", background="#0a1820";
function shape(slide,left,top,width,height,fill,text="",fontSize=24,color=pale,bold=false,align="left"){
 const box=slide.shapes.add({geometry:text?"textbox":"rect",position:{left,top,width,height},fill,line:{fill:"none",width:0}});
 if(text){box.text=text;box.text.style={typeface:"Aptos",fontSize,color,bold,alignment:align,verticalAlignment:"middle"};}
 return box;
}
for(const [i,[title,subtitle,items,notes]] of slides.entries()){
 const slide=deck.slides.add();
 slide.background.fill=background;
 shape(slide,0,0,1280,8,teal);
 if(i===0){
   shape(slide,74,160,1130,112,"none",title,78,pale,true);
   shape(slide,77,287,1125,75,"none",subtitle,40,teal);
   shape(slide,77,412,1100,48,"none",items[0],25,muted);
   shape(slide,77,462,1100,44,"none",items[1],22,muted);
 }else{
   shape(slide,74,55,1134,88,"none",title,47,pale,true);
   shape(slide,76,151,1135,52,"none",subtitle,24,teal);
   if(i===6){
     const bytes=await fs.readFile(path.join(workspace,"presentation/captures/overview.png"));
     slide.images.add({blob:new Uint8Array(bytes),contentType:"image/png",alt:"Actual MacroOps Overview with verified order and SLA KPIs",fit:"cover",position:{left:225,top:219,width:830,height:410}});
   }else if(i===5){
     for(const [j,item] of items.entries()){
       shape(slide,216,219+j*88,848,59,"#18323a");
       shape(slide,243,219+j*88,795,59,"none",item,26,pale,true,"center");
       if(j<items.length-1) shape(slide,639,278+j*88,2,29,teal);
     }
   }else{
     for(const [j,item] of items.entries()){
       const top=245+j*111;
       shape(slide,78,top+12,4,41,teal);
       shape(slide,105,top,1095,70,"none",item,32,pale,j===0);
     }
   }
   shape(slide,74,654,1132,1,"#2b454a");
   shape(slide,76,660,450,34,"none","MacroOps AI",14,muted);
   shape(slide,1100,660,106,34,"none",String(i+1).padStart(2,"0"),14,muted,false,"right");
 }
 slide.speakerNotes.text=notes;
}
const buildRoot=path.join(workspace,".presentation-build");
await fs.mkdir(buildRoot,{recursive:true});
const out=await fs.mkdtemp(path.join(buildRoot,"run-"));
const candidate=path.join(out,"candidate.pptx");
await (await PresentationFile.exportPptx(deck)).save(candidate);
const skill=process.env.MACROOPS_PRESENTATION_SKILL;
if(!skill || !process.env.MACROOPS_PRESENTATION_PYTHON) throw new Error("Set skill directory and Python for finalization.");
const {finalizePresentation}=await import(pathToFileURL(path.join(skill,"container_tools/artifact_tool_utils.mjs")));
await finalizePresentation({workspaceDir:workspace,candidatePath:candidate,
 finalPath:path.join(workspace,"presentation/MacroOps_AI_Final.pptx"),
 pythonExecutable:process.env.MACROOPS_PRESENTATION_PYTHON,
 integrityValidatorPath:path.join(skill,"container_tools/inspect_presentation_package_integrity.py"),
 layoutValidatorPath:path.join(skill,"container_tools/inspect_presentation_layout_geometry.py"),
 layoutArgs:["--expected-slide-size-emu","12192000,6858000","--validate-heading-fit"],
 explicitTotalSlideCount:15,fontPolicy:{basis:"design",families:["Aptos"]},verifyArtifactToolImport:true,
 receiptPath:path.join(out,"validation.json")});
for(const [i,slide] of deck.slides.items.entries()){
 const png=await deck.export({slide,format:"png",scale:0.45});
 await fs.writeFile(path.join(out,"slide-"+String(i+1).padStart(2,"0")+".png"),new Uint8Array(await png.arrayBuffer()));
}

