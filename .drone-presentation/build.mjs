import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const build = path.dirname(fileURLToPath(import.meta.url));
const workspace = path.dirname(build);
const skill = "C:/Users/shoxr/.codex/plugins/cache/openai-primary-runtime/presentations/26.1207.11428/skills/presentations";
const helper = await import(pathToFileURL(path.join(skill, "container_tools/artifact_tool_utils.mjs")).href);
const deck = Presentation.create({slideSize:{width:1280,height:720}});
const C = {ink:"#102431", dark:"#102430", bg:"#F3F6F3", white:"#F4FBF8", muted:"#4B6369",
  light:"#B6CBCA", teal:"#006A61", mint:"#77E4C7", edge:"#C6D6D2", amber:"#F8CA83"};
const font = "Arial";
const noLine = {style:"solid",fill:"none",width:0};

function shape(s, name, x,y,w,h, fill, geometry="rect", line=noLine) {
  return s.shapes.add({ name, geometry, position:{left:x,top:y,width:w,height:h},fill,line });
}
function text(s, name, value, x,y,w,h, {pt=18,color=C.ink,bold=false,align="left"}={}) {
  if (/^(Title|Subtitle|Panel heading)$/.test(name) && /\.$/.test(value)) throw Error(value);
  const box = shape(s,name,x,y,w,h,"none","textbox");
  box.text = value;
  box.text.style = {typeface:font,fontSize:`${pt}pt`,color,bold,alignment:align,
    verticalAlignment:"top",autoFit:"none",insets:0};
  return box;
}
function notes(s, cues, sources) {
  s.speakerNotes.text = helper.makeSpeakerNotesParagraphs({cues,sources});
}
function body(title, who, dark=false) {
  const s = deck.slides.add();
  s.background.fill = dark ? C.dark : C.bg;
  text(s,"Section",who,72,51,1100,23,{pt:12,bold:true,color:dark?C.mint:C.teal});
  text(s,"Title",title,72,91,1136,64,{pt:36,bold:true,color:dark?C.white:C.ink});
  return s;
}
function subtitle(s,value,dark=false) {
  text(s,"Subtitle",value.replace(/\.$/,""),74,168,1120,50,{pt:17,color:dark?C.light:C.muted});
}
function foot(s, value, dark=false) {
  text(s,"Source or caption",value,74,657,1100,22,{pt:11,color:dark?C.light:C.muted});
}
function arrow(s,x,y,dark=false) {
  shape(s,"Flow arrow",x,y,49,18,dark?C.mint:C.teal,"rightArrow");
}
async function photo(s,file,x,y,w,h,alt) {
  const bytes = await fs.readFile(path.join(build,file));
  s.images.add({blob:bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),
    contentType:"image/png",alt,fit:"cover",position:{left:x,top:y,width:w,height:h}});
}

// Speaker 1
{
  const s=deck.slides.add();
  s.background.fill=C.dark;
  await photo(s,"cover.png",560,0,720,720,"Simulated quadcopter banking over a street in the project’s chase view");
  text(s,"Course","SOC3050  /  TRACK B",64,136,490,30,{pt:15,color:C.mint,bold:true});
  text(s,"Title","Wi-Fi Drone\nController",64,214,490,164,{pt:49,color:C.white,bold:true});
  text(s,"Subtitle","Phone control of a simulated STM32 drone",66,417,451,78,{pt:21,color:C.light});
  text(s,"Visual credit","Project simulation render",66,648,440,23,{pt:11,color:C.light});
  notes(s,["Speaker 1: Open with the question we tested: can a phone fly a simulated drone and what happens when its connection drops?",
    "Introduce the four team members by contribution: Android app, Wi-Fi connection, horizontal flight, and rotation, altitude, and landing."],
    ["Project README, project overview and demo setup", "Project chase-view renderer, Mission3D with illustrative telemetry"]);
}
{
  const s=body("How the phone reaches the simulator","SPEAKER 2  /  WI-FI CONNECTION");
  subtitle(s,"The app connects to the laptop’s Wi-Fi IP address on TCP port 4000.");
  const cols=[
    ["Android phone","Sends joystick and\nflight commands"],
    ["Wokwi on the laptop","Runs the STM32 firmware\nand flight model"],
    ["3D ground station","Reads telemetry and\ndraws the chase view"],
  ];
  for(const [i,[title,desc]] of cols.entries()){
    const x=74+i*383;
    shape(s,"Component rule",x,300,325,4,i===1?C.teal:C.edge);
    text(s,"Panel heading",title,x,327,330,46,{pt:23,bold:true});
    text(s,"Component description",desc,x,388,335,105,{pt:18,color:C.muted});
    if(i<2) arrow(s,x+323,341);
  }
  notes(s,["Speaker 2: Point to the laptop in the center. Its Wi-Fi connection carries phone traffic to Wokwi, which forwards bytes to the simulated UART.",
    "Both devices use the same Wi-Fi network. On Windows, ipconfig shows which IPv4 address to enter in the app.",
    "The station connects locally to the same Wokwi service. It can display the drone's state while the phone sends commands.",
    "Use the next slide to walk through the connection from Wi-Fi to telemetry."],["README, Run the demo on Windows", "Lesson 14 wokwi.toml, rfc2217ServerPort"]);
}

// Speaker 2
{
  const s=body("How to fly from the phone","SPEAKER 1  /  ANDROID APP");
  subtitle(s,"Tap Take Off after telemetry appears. Release the sticks to hold position, heading, and altitude.");
  for (const [x,h,v,title] of [[74,"Left / right: strafe","Up / down: forward or back","Left stick  /  Move"],
      [650,"Left / right: turn","Up / down: climb or descend","Right stick  /  Rotate and height"]]) {
    text(s,"Panel heading",title,x,266,545,43,{pt:23,bold:true});
    shape(s,"Joystick outer circle",x+2,340,103,103,"#D7E8E4","ellipse");
    shape(s,"Joystick center",x+38,376,31,31,C.teal,"ellipse");
    text(s,"Horizontal axis",h,x+132,350,401,34,{pt:18});
    text(s,"Vertical axis",v,x+132,408,413,70,{pt:18});
  }
  text(s,"Landing action","Tap Land to return to the ground.",75,565,980,41,{pt:19,color:C.teal,bold:true});
  notes(s,["Speaker 1: Show the Android interface and explain what the two joysticks and flight buttons do.",
    "The app reads touch input, centers each stick on release, and shows telemetry and connection status.",
    "Hand off at the Connect button so Speaker 2 can explain and open the Wi-Fi link."],["Android controller README, control and frame descriptions",
    "MainActivity.java, Move and Rotate / Height joystick handling"]);
}
{
  const s=body("The station shows pitch and roll","SPEAKER 3  /  HORIZONTAL FLIGHT");
  await photo(s,"station.png",74,199,720,400,"Chase view rendered from sample telemetry, with a tilted drone and surrounding buildings");
  text(s,"Panel heading","Chase camera",837,229,345,50,{pt:23,bold:true});
  text(s,"View detail","Simulated pitch and roll show the drone leaning and banking.",837,292,355,108,{pt:19,color:C.muted});
  text(s,"View detail","Streets and buildings give the pilot fixed landmarks.",837,437,355,106,{pt:19,color:C.muted});
  foot(s,"Project simulation render from sample telemetry");
  notes(s,["Speaker 3: Tap Take Off, then show forward movement and a sideways bank relative to the buildings in the live station.",
    "The renderer uses the simulator's actual pitch and roll fields. Lean changes with acceleration and corrections, so it need not stay fixed.",
    "Stop horizontal movement and hand the phone to Speaker 4 while the drone is hovering."],
    ["Mission3D renderer and Lesson 14 city geometry", "Lesson 14 Main.c, telemetry task"]);
}

// Speaker 3
{
  const s=body("The STM32 steers relative to its heading","SPEAKER 3  /  HORIZONTAL FLIGHT");
  subtitle(s,"The left stick changes the drone’s horizontal position target while the pilot holds it.");
  const flow=[["Read the left stick","The input requests forward,\nbackward, or sideways motion."],
    ["Use the heading","The firmware translates the\nrequest into map coordinates."],
    ["Pitch or roll","The drone leans to accelerate\nand correct its position."]];
  for(const [i,[heading,desc]] of flow.entries()){
    const x=74+i*383;
    text(s,"Panel heading",heading,x,295,330,43,{pt:23,bold:true,color:C.teal});
    text(s,"Sequence detail",desc,x,364,335,126,{pt:18});
    if(i<2) arrow(s,x+322,307);
  }
  notes(s,["Speaker 3: Use forward motion as the example. The firmware turns the body-relative input into a horizontal position target.",
    "The controller compares the estimated state with the target and adjusts thrust and tilt. Once the stick returns to center, the target stops advancing.",
    "Connect this back to the lean visible in the chase view."],
    ["Android controller README, stick update interval", "Lesson 14 flight.c, HOLD and control loop", "Lesson 14 world.c, forces and attitude update"]);
}
{
  const s=body("The firmware lands after a link loss","SPEAKER 4  /  LANDING AND FAILSAFE",true);
  text(s,"Timeout value","1 second",72,210,640,123,{pt:71,color:C.mint,bold:true});
  text(s,"Timeout definition","of simulated time without a valid stick update",77,350,1120,42,{pt:22,color:C.white});
  const modes=[["PHONE_LOST","The watchdog expires"],["LAND","The drone descends"],["DISARMED","The controller cuts thrust"]];
  for(const [i,[label,desc]] of modes.entries()){
    const x=76+i*382;
    text(s,"Panel heading",label,x,487,312,43,{pt:24,color:C.white,bold:true});
    text(s,"Transition detail",desc,x,543,338,49,{pt:17,color:C.light});
    if(i<2) arrow(s,x+302,493,true);
  }
  notes(s,["Speaker 4: The one second is the time until landing starts. Descent and disarming take additional simulated time.",
    "A delayed joystick frame cannot interrupt the failsafe landing. The host tests exercised that condition.",
    "With the drone hovering and the station visible, switch off Wi-Fi on the phone. Leave Wokwi running and point out each stage until the drone disarms."],
    ["Lesson 14 flight.c, phone watchdog and landing states", "Lesson 14 host flight tests, phone timeout checks"]);
}

// Speaker 4
{
  const s=body("The right stick changes heading and height","SPEAKER 4  /  ROTATION AND ALTITUDE");
  const actions=[["01","Turn left or right","The stick updates the heading target while it is held."],
    ["02","Climb or descend","The stick raises or lowers the altitude target."],
    ["03","Release to hold","The firmware keeps the new heading and height."]];
  for(const [i,[n,head,desc]] of actions.entries()){
    const y=217+i*124;
    text(s,"Step",n,75,y+2,83,51,{pt:25,color:C.teal,bold:true});
    text(s,"Panel heading",head,170,y,1010,44,{pt:24,bold:true});
    text(s,"Demo cue",desc,172,y+51,1030,42,{pt:18,color:C.muted});
    if(i<2) shape(s,"Step rule",173,y+102,1000,1,C.edge);
  }
  notes(s,["Speaker 4: Turn the drone, then climb slightly with the right stick. Let it settle and point out the heading and altitude hold.",
    "The right stick sets the rate of change. The firmware bounds the altitude target, and the Land button starts a descent.",
    "Return to a low hover for the disconnect demonstration on the next slide."],
    ["Lesson 14 flight.c, phone input and HOLD controller", "README, Fly and land"]);
}
{
  const s=body("Host tests recorded two completed missions","SPEAKER 4  /  RESULTS AND LIMITS");
  subtitle(s,"The host tests used the default autonomous mission. The live demo exercises manual phone control.");
  const values=[
    ["Measured outcome","No wind","8 m/s wind + gusts"],
    ["Mission start to landing","57.7 s","61.0 s"],
    ["Landing error from home","0.64 m","0.45 m"],
    ["Touchdown speed","0.41 m/s","0.43 m/s"],
  ];
  const t=s.tables.add({rows:4,columns:3,left:74,top:243,width:1118,height:235,
    columnWidths:[515,235,368],values});
  t.borders.assign({style:"solid",fill:C.edge,width:1});
  for (let r=0;r<4;r++){
    t.rows[r].height=r===0?56:58;
    for(let c=0;c<3;c++){
      const cell=t.getCell(r,c);
      cell.fill=r===0?C.dark:r%2===0?"#E6F0ED":"#F7FAF8";
      cell.text.style={typeface:font,fontSize:"19pt",bold:r===0,color:r===0?C.white:C.ink,
        alignment:c===0?"left":"right",verticalAlignment:"middle"};
    }
  }
  text(s,"Project limit","The 3D buildings are visual landmarks without collision detection.",75,551,1100,51,{pt:19,color:C.teal,bold:true});
  foot(s,"Source: Lesson 14 host flight test record");
  notes(s,["Speaker 4: Explain what was measured: the recorded tests flew the default waypoint route in still air and with steady wind plus gusts.",
    "The two runs finished in roughly one minute and landed within a meter of home. Keep these results separate from any timing you record for today's phone demo.",
    "Close by connecting the live link-loss demonstration to the controller design. The scene is simulated, and buildings have no collision model."],
    ["evidence/host-tests.txt, default mission sections for no wind and wind 8 m/s + gusts", "README, chase view and building scope"]);
}

{
  const s=body("Connecting the phone and checking telemetry","SPEAKER 2  /  WI-FI CONNECTION");
  subtitle(s,"The app sends commands while Wokwi streams telemetry to both the phone and the ground station.");
  const steps=[["01","Join the same Wi-Fi","Connect the phone and the Wokwi laptop to one network."],
    ["02","Enter the laptop’s IPv4 address","Use ipconfig on the laptop, then tap Connect in the app."],
    ["03","Check the telemetry","Look for flight mode and altitude before takeoff."]];
  for(const [i,[n,head,desc]] of steps.entries()){
    const y=233+i*113;
    text(s,"Step",n,75,y+2,83,48,{pt:24,color:C.teal,bold:true});
    text(s,"Panel heading",head,170,y,1010,42,{pt:23,bold:true});
    text(s,"Setup detail",desc,172,y+46,1030,42,{pt:18,color:C.muted});
    if(i<2) shape(s,"Step rule",173,y+94,1000,1,C.edge);
  }
  notes(s,["Speaker 2: Show the laptop's current Wi-Fi IPv4 address and connect the phone to it.",
    "The phone sends checksummed joystick frames about every 100 milliseconds during flight. The station listens through its own local serial connection to Wokwi.",
    "Once flight mode and altitude are visible, hand off to Speaker 3 to take off."],
    ["README, Connect your phone", "Android controller README, stick frame format and update interval"]);
}

const authored = deck.slides.items;
deck.slides.reorder([0,2,1,8,4,3,6,5,7].map(i=>authored[i].id));

for (const [i,s] of deck.slides.items.entries()){
  const img=await deck.export({slide:s,format:"png",scale:1});
  await fs.writeFile(path.join(build,`slide-${i+1}.png`),new Uint8Array(await img.arrayBuffer()));
}
const candidatePath=path.join(build,"candidate.pptx");
await (await PresentationFile.exportPptx(deck)).save(candidatePath);

const result=await helper.finalizePresentation({
  workspaceDir:workspace,candidatePath,finalPath:path.join(workspace,"deliverables","SOC3050 Drone Presentation - Team Roles.pptx"),
  pythonExecutable:"C:/Users/shoxr/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe",
  integrityValidatorPath:path.join(skill,"container_tools/inspect_presentation_package_integrity.py"),
  layoutValidatorPath:path.join(skill,"container_tools/inspect_presentation_layout_geometry.py"),
  layoutArgs:["--expected-slide-size-emu","12192000,6858000","--validate-bullet-geometry","--require-native-table-slide","9"],
  requestedContentSlideCount:8,requiredNativeTableOwnerSlides:[9],
  fontPolicy:{basis:"design",families:[font]}, verifyArtifactToolImport:true,
  receiptPath:path.join(build,"validation-team-roles.json"),
});
console.log(result);
