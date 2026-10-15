
const items={
 Q1:{title:"The booking process was easy to understand.",scenario:"Fictional travel-booking page.",context:"Usability study of a fictional travel-booking task. Interpret the item in light of the task and displayed process, without assuming experiences not recorded.",task:"Inspect the total trip price and cancellation terms. Opening the booking summary is optional; do not enter personal or payment information.",goal:"Inspect both the displayed price and cancellation policy; opening the booking summary is optional.",taskType:"booking"},
 Q2:{title:"The information provided was sufficient to make a decision.",scenario:"Fictional library catalogue.",context:"Usability study of a fictional library catalogue task. Interpret the item in light of the information shown and actions actually recorded.",task:"Check availability and pickup details, optionally inspect the reviews area, then decide whether the information is sufficient to reserve the book.",goal:"Use the displayed details to decide whether you have enough information to reserve.",taskType:"library"},
 Q3:{title:"The next step in the process was clear.",scenario:"Fictional event registration.",context:"Usability study of a fictional event-registration task. Interpret the item in light of the displayed confirmation and actions actually recorded.",task:"After the page says a verification link was sent, find the next-step instructions. Request a resend only if you think it is needed.",goal:"Find the next-step instructions; resending the fictional confirmation is optional.",taskType:"registration"},
 Q4:{title:"The service gave enough feedback about the action taken.",scenario:"Fictional food-ordering page.",context:"Usability study of a fictional food-ordering task. Interpret the item in light of the feedback displayed after actions.",task:"Add tomato soup to the basket and inspect the basket count and available feedback. Decide whether the result is clear.",goal:"Add the item and inspect the visible count/feedback; no confirmation toast is intentionally shown.",taskType:"basket"},
 Q5:{title:"The instructions made it clear how to complete the task.",scenario:"Fictional online form.",context:"Usability study of a fictional form task. Interpret the item in light of instructions, validation feedback, and actions actually recorded.",task:"Choose a pickup location and submit the fictional form. Notice any required-field feedback; do not enter personal information.",goal:"Submit the form with a pickup location and observe the response.",taskType:"form"}
};
const scale=["Strongly disagree","Disagree","Somewhat disagree","Neither agree nor disagree","Somewhat agree","Agree","Strongly agree"];
const outcomeItems=[
 ["agency","I felt in control of my final explanation."],
 ["authenticity","My final explanation reflects my own view."],
 ["helpfulness","The suggestions helped me express my reasoning."],
 ["influence","The suggestions influenced how I explained my rating."],
 ["effort","Writing this explanation required mental effort."]
];
const $=id=>document.getElementById(id);
function announce(message){
 const region=$("timerAnnouncement");
 if(region) region.textContent=message;
}
function showTransition(message,kind="success"){
 const notice=$("transitionNotice");
 notice.className="notice transition-notice notice--"+kind;
 notice.textContent=message;
 notice.hidden=false;
}
let candidates=[],trialStarted=null,activeItem=null,initialRating=null,modelInputText="",preDisplayText="",generationStartedAt=null,firstCharacterAt=null,shownAt=null,reflectionWaitMs=0,generationMs=0,trialBusy=false,trialSaved=false,timerHandle=null;
let generationAbortController=null,speculativeGenerationId=null,speculativeData=null,speculativeError=null,speculativeCancelPromise=Promise.resolve();
let participantStartedWriting=false,speculativeInvalidated=false,intervalElapsed=false,speculativeFinalizeStarted=false;
let taskStarted=null,taskEvents=[],taskState={},taskFinished=false;
let sessionData=null,activeTrial=null,sessionStarted=false,eventQueue=Promise.resolve(),eventLoggingFailed=false;
let savedResponses=[],viewingPosition=0,reviewMode=false,loadedReviewResponse=null;
let CONDITION_INFO={};
for(let n=1;n<=7;n++){
 const label=document.createElement("label"),radio=document.createElement("input");
 const number=document.createElement("span"),description=document.createElement("span");
 label.className="rating-option";
 number.className="rating-number";number.textContent=String(n);
 description.className="rating-description";description.textContent=scale[n-1];
 radio.type="radio";radio.name="rating";radio.value=n;radio.id="rating-"+n;
 radio.setAttribute("aria-label",n+" - "+scale[n-1]);
 radio.addEventListener("change",()=>beginTrial(n));
 label.append(radio,number,description);$("ratings").append(label);
}
for(const [key,question] of outcomeItems){
 const group=document.createElement("fieldset");group.className="outcome-card";
 const title=document.createElement("legend");title.textContent=question;group.append(title);
 const options=document.createElement("div");options.className="outcome-options";
 for(let n=1;n<=7;n++){
  const label=document.createElement("label");label.className="outcome-option";
  const radio=document.createElement("input");radio.type="radio";radio.name="outcome-"+key;radio.value=String(n);radio.dataset.outcome=key;radio.id="outcome-"+key+"-"+n;radio.setAttribute("aria-label",n+" - "+scale[n-1]);
  const text=document.createElement("span");text.textContent=String(n);
  label.append(radio,text);options.append(label);
 }
 const naLabel=document.createElement("label");naLabel.className="outcome-option";
 const na=document.createElement("input");na.type="radio";na.name="outcome-"+key;na.value="NA";na.dataset.outcome=key;na.id="outcome-"+key+"-na";
 const naText=document.createElement("span");naText.textContent="Not applicable";
 naLabel.append(na,naText);options.append(naLabel);
 group.append(options);$("outcomes").append(group);
}
function ratingLabel(n){return n+" - "+scale[n-1]}
function currentRating(){const x=document.querySelector('input[name="rating"]:checked');return x?Number(x.value):null}
function resetItem(){
 $("generateRetry").hidden=true;
 if(timerHandle!==null){clearInterval(timerHandle);timerHandle=null}
 candidates=[];trialStarted=null;initialRating=null;modelInputText="";preDisplayText="";generationStartedAt=null;firstCharacterAt=null;shownAt=null;reflectionWaitMs=0;generationMs=0;trialBusy=false;trialSaved=false;loadedReviewResponse=null;
 $("save").textContent="Save item response";
 taskStarted=performance.now();taskEvents=[];taskState={basketCount:0};taskFinished=false;
 $("taskDone").disabled=!activeTrial;$("taskUI").replaceChildren();
 $("questionArea").hidden=true;$("timer").hidden=true;
 $("own").disabled=true;$("own").value="";$("finalText").value="";$("save").disabled=false;$("finalArea").hidden=true;$("suggestions").replaceChildren();$("suggestions").hidden=true;$("timer").textContent=activeTrial?"Complete the short task, then select a rating.":"Start or resume a session first.";
 $("status").textContent="";$("status").className="notice transition-notice";document.querySelectorAll('input[name="rating"]').forEach(x=>{x.checked=false;x.disabled=true});
 document.querySelectorAll("[data-outcome]").forEach(x=>{x.checked=false});
}
function renderTask(){
 $("taskInstruction").textContent=activeItem.task;
 $("taskGoal").textContent="Task goal: "+activeItem.goal;
 const surfaces={
 booking:`<div class="metric"><strong>Trip overview</strong><p>Oslo to Bergen · 2 nights · One passenger</p><p>Total price and cancellation details are available below.</p><button data-action="show_total">Show total price</button><p id="totalReveal" hidden>Total price: NOK 1,200</p><button data-action="view_cancellation">Read cancellation policy</button><p id="cancelReveal" hidden>Cancellation is permitted until 24 hours before departure.</p><button data-action="continue_booking">Continue to booking</button><p id="bookingReveal" hidden>Booking summary opened.</p></div>`,
 library:`<div class="metric"><strong>Book: Practical Interface Design</strong><p>Author: A. Example · Year: 2024</p><button data-action="check_availability">Check availability</button><p id="availabilityReveal" hidden>Two copies are available.</p><button data-action="check_pickup">Check pickup location</button><p id="pickupReveal" hidden>Pickup: Central Library.</p><button data-action="check_reviews">Look for reader reviews</button><p id="reviewsReveal" hidden>No reader reviews are available.</p><button data-action="reserve_book">Reserve this book</button><p id="reserveReveal" hidden>Reservation request recorded in this prototype.</p></div>`,
 registration:`<div class="metric"><strong>Registration confirmation</strong><p>We've sent a verification link to the address entered in the previous step.</p><button data-action="open_next_steps">Show next-step instructions</button><p id="nextStepsReveal" hidden>Check the inbox for the verification link. The link expires after 30 minutes.</p><p style="margin-top:1.5rem">Didn't receive the message?</p><button data-action="resend_confirmation">Resend confirmation</button><p id="resendReveal" hidden>A resend request was recorded.</p></div>`,
 basket:`<div class="metric"><strong>Tomato soup · NOK 89</strong><p>Basket count: <strong id="basketCount">0</strong></p><button data-action="add_to_basket">Add soup to basket</button><p class="muted">The basket count updates, but no confirmation toast is shown.</p></div>`,
 form:`<div class="metric"><strong>Pickup request</strong><label>Pickup location <select id="pickupSelect"><option value="">Choose a location</option><option value="central">Central Library</option><option value="west">West Library</option></select></label><p class="muted">Location is required. No name, email, or other personal details are requested.</p><button data-action="submit_form">Submit form</button><p id="formMessage" role="status"></p></div>`
 };
 $("taskUI").innerHTML=surfaces[activeItem.taskType];
}
function describeTaskEvents(){
 if(!taskEvents.length)return "Observed task behavior: no interaction actions were recorded before the participant marked the task complete.";
 const labels={show_total:"viewed total price",view_cancellation:"opened cancellation policy",continue_booking:"continued to booking",check_availability:"checked availability",check_pickup:"checked pickup location",check_reviews:"looked for reader reviews",reserve_book:"selected reserve",open_next_steps:"opened next-step instructions",resend_confirmation:"requested another confirmation",add_to_basket:"clicked add to basket",select_pickup_location:"selected a pickup location",submit_form:"submitted the form",validation_error:"encountered a required-field validation message"};
 const counts={};for(const e of taskEvents)counts[e.action]=(counts[e.action]||0)+1;
 return "Observed task behavior: "+Object.entries(counts).map(([action,count])=>labels[action]+" ("+count+(count===1?" time)":" times)")).join("; ")+".";
}
async function recordTaskAction(action,extra={}){
 const event={action,relative_ms:taskStarted===null?null:Math.round(performance.now()-taskStarted),...extra};taskEvents.push(event);await logEvent("task_action",event);
}
function renderItem(){
 if(!activeTrial){activeItem=null;$("title").textContent="No active trial";$("scenario").textContent="Start or resume the session to load its assigned trial.";$("taskInstruction").textContent="";$("taskGoal").textContent="";$("taskUI").replaceChildren();resetItem();return}
 activeItem=items[activeTrial.item_id];
 $("title").textContent=activeItem.title;
 $("scenario").textContent=activeItem.scenario;
 $("trialProgress").textContent=(reviewMode?"Reviewing task ":"Task ")+(viewingPosition+1)+" of 5";
 $("progressFill").style.width=((sessionData.next_index/5)*100)+"%";
 $("progressTrack").setAttribute("aria-valuenow",String(sessionData.next_index));
 $("trialLabel").textContent=reviewMode
  ?"Saved task · You can revise your response; the recorded task actions remain unchanged."
  :"Assigned task loaded. Please follow the instructions below.";
 resetItem();renderTask();
}
function savedResponseForTrial(trial){
 return savedResponses.find(r=>r.condition_code===trial.condition_code&&r.item_id===trial.item_id)||null;
}
function updateTrialNavigation(){
 if(!sessionData)return;
 const index=viewingPosition,progress=sessionData.next_index,total=sessionData.schedule.length;
 $("trialNavigation").hidden=false;
 $("previousTrial").disabled=index<=0||trialBusy;
 const canAdvance=index<Math.min(progress,total-1);
 $("nextTrial").disabled=!canAdvance||trialBusy;
 $("nextTrial").textContent=index+1<progress?"Next saved task →":"Return to current task →";
 $("navigationStatus").textContent=reviewMode
  ? "Reviewing saved task "+(index+1)+" of "+total
  : "Task "+(index+1)+" of "+total+(index===progress?" · Current task":"");
 $("returnSessionSummary").hidden=!(sessionData.complete&&reviewMode);
}
function showTrialAtPosition(position){
 if(!sessionData||!sessionData.schedule.length)return;
 viewingPosition=Math.max(0,Math.min(position,sessionData.schedule.length-1));
 reviewMode=viewingPosition<sessionData.next_index;
 activeTrial=sessionData.schedule[viewingPosition];
 $("trialPanel").hidden=false;$("sessionComplete").hidden=true;$("sessionFeedback").hidden=true;
 $("taskPanel").hidden=false;$("questionArea").hidden=true;$("timer").hidden=true;$("suggestions").hidden=true;
 renderItem();
 if(reviewMode){
  const saved=savedResponseForTrial(activeTrial);
  if(saved)restoreReviewResponse(saved);
  else{
   $("status").className="notice notice--error transition-notice";
   $("status").textContent="This completed task has no response record to review. Return to the current task or investigate the test data.";
   $("taskUI").querySelectorAll("button,select").forEach(el=>el.disabled=true);
   $("taskDone").disabled=true;
  }
 }else{
  $("taskPanel").hidden=false;$("taskDone").hidden=false;
 }
 updateTrialNavigation();
}
function loadCurrentTrial(){
 if(!sessionData)return;
 if(sessionData.complete){
  activeTrial=null;activeItem=null;reviewMode=false;loadedReviewResponse=null;
  resetItem();
  $("trialProgress").textContent="Session complete: 5 of 5 trials saved.";
  $("trialLabel").textContent="";
  $("trialPanel").hidden=true;
  $("trialNavigation").hidden=true;
  $("sessionComplete").hidden=false;
  $("reviewResponses").hidden=false;
  $("sessionFeedback").hidden=false;
  $("sessionStatus").textContent="All five assigned trials are saved. You can review or revise your saved responses before completing final feedback.";
  return;
 }
 $("sessionComplete").hidden=true;$("reviewResponses").hidden=true;
 showTrialAtPosition(sessionData.next_index);
}
function restoreTaskVisualState(actions){
 const map={
  show_total:["totalReveal"],view_cancellation:["cancelReveal"],continue_booking:["bookingReveal"],
  check_availability:["availabilityReveal"],check_pickup:["pickupReveal"],check_reviews:["reviewsReveal"],
  reserve_book:["reserveReveal"],open_next_steps:["nextStepsReveal"],resend_confirmation:["resendReveal"]
 };
 let basket=0,formSubmitted=false,pickup="";
 for(const action of actions||[]){
  (map[action.action]||[]).forEach(id=>{if($(id))$(id).hidden=false});
  if(action.action==="add_to_basket")basket++;
  if(action.action==="select_pickup_location")pickup=action.selected_value==="none"?"":action.selected_value;
  if(action.action==="submit_form")formSubmitted=true;
 }
 if($("basketCount"))$("basketCount").textContent=String(basket);
 if($("pickupSelect"))$("pickupSelect").value=pickup;
 if($("formMessage")&&formSubmitted)$("formMessage").textContent=pickup?"Form submitted successfully.":"Please select a pickup location.";
}
function restoreReviewResponse(response){
 loadedReviewResponse=response;const p=response.payload||{};
 reviewMode=true;trialSaved=true;initialRating=Number(p.rating);
 candidates=(response.candidate_rationales&&response.candidate_rationales.length)
  ? response.candidate_rationales.slice()
  : [...(p.selected_rationales||[]),...(p.not_selected_rationales||[])];
 modelInputText=p.self_input_to_model||"";preDisplayText=p.pre_display_text||"";
 taskEvents=Array.isArray(p.task_actions)?p.task_actions.slice():[];
 taskStarted=performance.now()-Number(p.task_duration_ms||0);taskFinished=true;
 restoreTaskVisualState(taskEvents);
 $("taskUI").querySelectorAll("button,select").forEach(el=>el.disabled=true);
 $("taskDone").disabled=true;$("taskDone").textContent="Task completed · read only";
 $("taskDone").hidden=false;
 document.querySelectorAll('input[name="rating"]').forEach(el=>{
  el.checked=Number(el.value)===initialRating;el.disabled=false;
 });
 $("questionArea").hidden=false;
 $("own").value=preDisplayText;$("own").disabled=false;
 $("timer").hidden=true;$("generateRetry").hidden=true;
 const wrap=$("suggestions");wrap.replaceChildren();wrap.hidden=false;
 appendReviewSectionHeading(wrap);
 candidates.forEach((text,i)=>{
  const d=document.createElement("div");d.className="candidate";
  const label=document.createElement("label"),check=document.createElement("input");
  check.type="checkbox";check.id="candidate-"+i;
  check.checked=(p.selected_rationales||[]).includes(text);
  label.append(check,document.createTextNode(" "+text));d.append(label);wrap.append(d);
 });
 shownAt=performance.now();$("finalText").value=p.final_text||"";$("finalArea").hidden=false;
 for(const [key] of outcomeItems){
  const value=(p.outcome_ratings||{})[key];
  const el=document.querySelector('input[name="outcome-'+key+'"][value="'+String(value===null||value===undefined?"":value)+'"]');
  document.querySelectorAll('input[name="outcome-'+key+'"]').forEach(radio=>radio.checked=false);
  if(el)el.checked=true;
 }
 $("save").textContent="Save response revision";$("save").disabled=false;
 $("status").className="review-mode-notice";
 $("status").textContent="Review mode. You can change your rating, explanation, suggestion selections and experience ratings. Saving records a new revision; the original response and task history are retained.";
 $("finalArea").hidden=false;
}
function appendReviewSectionHeading(parent){
 const heading=document.createElement("h3");heading.textContent="Optional rationale suggestions";parent.append(heading);
}
async function refreshSavedResponses(){
 if(!sessionStarted)return;
 const response=await fetch("/api/session/"+encodeURIComponent($("pid").value.trim())+"/responses");
 if(!response.ok)throw new Error("Could not load saved responses.");
 savedResponses=(await response.json()).responses||[];
}
function reviewHasUnsavedChanges(){
 if(!reviewMode||!loadedReviewResponse)return false;
 const p=loadedReviewResponse.payload||{};
 const selected=candidates.filter((_,i)=>$("candidate-"+i)&&$("candidate-"+i).checked);
 const originalSelected=p.selected_rationales||[];
 const sorted=(values)=>values.slice().sort((a,b)=>String(a).localeCompare(String(b)));
 if(initialRating!==Number(p.rating))return true;
 if($("own").value!==(p.pre_display_text||""))return true;
 if($("finalText").value!==(p.final_text||""))return true;
 if(JSON.stringify(sorted(selected))!==JSON.stringify(sorted(originalSelected)))return true;
 for(const [key] of outcomeItems){
  const selectedOutcome=document.querySelector('input[name="outcome-'+key+'"]:checked');
  const current=!selectedOutcome?null:(selectedOutcome.value==="NA"?"NA":Number(selectedOutcome.value));
  const original=(p.outcome_ratings||{})[key]??null;
  if(current!==original)return true;
 }
 return false;
}
async function leaveCurrentTaskIfNeeded(targetPosition){
 if(reviewMode){
  if(reviewHasUnsavedChanges()){
   return window.confirm("Discard unsaved edits to this saved response? The saved response will remain unchanged.");
  }
  return true;
 }
 if(viewingPosition!==sessionData.next_index)return true;
 const hasWork=trialStarted!==null||taskEvents.length>0||taskFinished;
 if(!hasWork)return true;
 if(trialBusy)return false;
 const confirmed=window.confirm("Leave this unfinished task? Any unsaved rating or response text will be discarded. Already-recorded interaction events remain in the audit history.");
 if(!confirmed)return false;
 await logEvent("trial_navigation_abandoned",{from_position:viewingPosition,to_position:targetPosition,task_finished:taskFinished,rating_started:trialStarted!==null,relative_ms:elapsed()});
 if(timerHandle!==null){clearInterval(timerHandle);timerHandle=null}
 if(speculativeGenerationId)await cancelSpeculativeGeneration();
 return true;
}
async function navigateToPosition(targetPosition){
 if(!sessionData||targetPosition<0||targetPosition>=sessionData.schedule.length||targetPosition===viewingPosition)return;
 if(!await leaveCurrentTaskIfNeeded(targetPosition))return;
 showTrialAtPosition(targetPosition);
}
function showSessionSummary(){
 if(!sessionData||!sessionData.complete)return;
 activeTrial=null;activeItem=null;reviewMode=false;
 $("trialPanel").hidden=true;$("trialNavigation").hidden=true;
 $("sessionComplete").hidden=false;$("reviewResponses").hidden=false;$("sessionFeedback").hidden=false;
 $("sessionStatus").textContent="All five assigned trials are saved. You can review or revise your saved responses before completing final feedback.";
}
async function startOrResumeSession(){
 const code=$("pid").value.trim();
 if(!/^[A-Za-z0-9_-]{3,64}$/.test(code)){
  $("sessionStatus").className="notice notice--error session-status";
  $("sessionStatus").textContent="Use a pseudonymous code with 3-64 letters, numbers, underscores or hyphens.";
  return;
 }
 $("startSession").disabled=true;
 try{
  const conditionResponse=await fetch("/api/conditions");
  if(!conditionResponse.ok)throw new Error("Could not load condition definitions.");
  CONDITION_INFO=await conditionResponse.json();
  const response=await fetch("/api/session/start",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({participant_code:code})});
  if(!response.ok)throw new Error("Could not start/resume session.");
  sessionData=await response.json();sessionStarted=true;
  await refreshSavedResponses();
  $("sessionStatus").className="notice notice--info session-status";
  $("pid").disabled=true;
  $("startSession").textContent="Session loaded";
  $("sessionStatus").textContent=sessionData.complete?"This session is already complete.":"Session loaded. Complete the five tasks in the order shown.";
  loadCurrentTrial();
 }catch(error){$("sessionStatus").className="notice notice--error session-status";$("sessionStatus").textContent=String(error);$("startSession").disabled=false}
}
$("taskUI").addEventListener("click",async(event)=>{
 const button=event.target.closest("button[data-action]");if(!button||!activeItem||taskFinished)return;
 const action=button.dataset.action;
 if(action==="show_total")$("totalReveal").hidden=false;
 if(action==="view_cancellation")$("cancelReveal").hidden=false;
 if(action==="continue_booking")$("bookingReveal").hidden=false;
 if(action==="check_availability")$("availabilityReveal").hidden=false;
 if(action==="check_pickup")$("pickupReveal").hidden=false;
 if(action==="check_reviews")$("reviewsReveal").hidden=false;
 if(action==="reserve_book")$("reserveReveal").hidden=false;
 if(action==="open_next_steps")$("nextStepsReveal").hidden=false;
 if(action==="resend_confirmation")$("resendReveal").hidden=false;
 if(action==="add_to_basket"){taskState.basketCount++;$("basketCount").textContent=String(taskState.basketCount)}
 if(action==="submit_form"){
  const pickup=$("pickupSelect").value;
  await recordTaskAction("submit_form",{pickup_selected:Boolean(pickup)});
  if(!pickup){$("formMessage").textContent="Please select a pickup location.";await recordTaskAction("validation_error",{field:"pickup_location"})}
  else $("formMessage").textContent="Form submitted successfully.";
  return;
 }
 await recordTaskAction(action);
});
$("taskUI").addEventListener("change",async(event)=>{
 if(event.target.id==="pickupSelect"&&!taskFinished){
  await recordTaskAction("select_pickup_location",{selected_value:event.target.value||"none"});
 }
});
$("taskDone").addEventListener("click",async()=>{
 if(taskFinished)return;taskFinished=true;$("taskDone").disabled=true;
 $("taskUI").querySelectorAll("button,select").forEach(el=>el.disabled=true);
 document.querySelectorAll('input[name="rating"]').forEach(x=>x.disabled=false);
 const summary=describeTaskEvents();
 await logEvent("task_completed",{task_type:activeItem.taskType,actions:taskEvents,behavior_summary:summary,relative_ms:Math.round(performance.now()-taskStarted)});
 $("questionArea").hidden=false;
 $("timer").hidden=false;
 $("timer").textContent="Task recorded. Select a rating. You may write an explanation or leave it blank.";
 $("title").focus();
});
async function logEvent(type,payload={}){
 if(!sessionStarted||!activeTrial)return;
 const eventBody={participant_code:$("pid").value.trim(),condition:activeTrial.condition_code,item_id:activeTrial.item_id,event_type:type,payload};
 eventQueue=eventQueue.then(async()=>{
  const response=await fetch("/api/event",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(eventBody)});
  if(!response.ok)throw new Error("HTTP "+response.status+" while saving event "+type);
 }).catch(error=>{
  eventLoggingFailed=true;console.error("event log failed",error);
  $("status").className="notice transition-notice notice--error";
  $("status").textContent="Warning: an event could not be logged. Do not use this session as research data.";
 });
 await eventQueue;
}
function elapsed(){return trialStarted===null?0:Math.round(performance.now()-trialStarted)}
function showCandidates(){
 const wrap=$("suggestions");wrap.replaceChildren();
 const h=document.createElement("h3");h.textContent="Optional rationale suggestions";wrap.append(h);
 $("suggestions").hidden=false;
 candidates.forEach((text,i)=>{
  const d=document.createElement("div");d.className="candidate";
  const label=document.createElement("label"),check=document.createElement("input");check.type="checkbox";check.id="candidate-"+i;
  check.addEventListener("change",()=>logEvent(check.checked?"candidate_selected":"candidate_deselected",{candidate_id:"C"+(i+1),candidate_text:text,relative_ms:elapsed()}));
  label.append(check,document.createTextNode(" "+text));d.append(label);wrap.append(d);
 });
 shownAt=performance.now();preDisplayText=$("own").value;
 $("own").disabled=true;$("finalText").value=preDisplayText;$("finalArea").hidden=false;
 announce("Three optional rationale suggestions are now available.");
 logEvent("suggestions_displayed",{candidate_count:candidates.length,pre_display_text:preDisplayText,pre_display_length:preDisplayText.length,relative_ms:elapsed()});
}
function generationRequest(selfInput,generationId=null,speculative=false){
 return {
  participant_code:$("pid").value.trim(),condition:activeTrial.condition_code,item_id:activeTrial.item_id,
  item_text:activeItem.title,rating:initialRating,scale_labels:"1 = strongly disagree; 7 = strongly agree",
  task_context:activeItem.context,behavior_notes:describeTaskEvents(),self_input:selfInput,speculative,
  ...(generationId?{generation_id:generationId}:{})
 };
}
function showGenerationFailure(error){
 trialBusy=false;$("own").disabled=false;
 $("status").textContent="Generation failed. This attempt must be flagged and not silently treated as a complete trial.";
 $("timer").textContent="Generation failed. You may retry for software testing, but record the failure.";
 announce("Suggestion generation failed. Retry is available for development testing.");
 $("status").className="notice transition-notice notice--error";
 $("generateRetry").hidden=false;
 void logEvent("generation_failed",{message:String(error).slice(0,300),relative_ms:elapsed()});
}
async function displayGeneratedSuggestions(data){
 generationMs=data.generation_ms;candidates=data.rationales;showCandidates();
 $("timer").textContent="Suggestions are optional. You may select any that help, edit the final explanation, or leave the final rationale empty.";
 await logEvent("generation_completed",{generation_ms:generationMs,generator:data.generator,model_input_length:modelInputText.length,relative_ms:elapsed()});
 if(data.generator&&data.generator.provider==="mock"){
  $("status").className="notice transition-notice notice--warning";
  $("status").textContent="MOCK OUTPUT: development testing only. Do not use these responses as study data.";
 }
}
function cancelSpeculativeGeneration(){
 if(!speculativeGenerationId||speculativeInvalidated||speculativeFinalizeStarted)return speculativeCancelPromise;
 speculativeInvalidated=true;speculativeData=null;
 if(generationAbortController)generationAbortController.abort();
 const payload={participant_code:$("pid").value.trim(),condition:activeTrial.condition_code,item_id:activeTrial.item_id,generation_id:speculativeGenerationId};
 speculativeCancelPromise=fetch("/api/generate/cancel",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)})
  .then(response=>{if(!response.ok)throw new Error("Could not cancel speculative generation.");return response.json()})
  .catch(error=>{console.error("speculative generation cancellation failed",error);});
 return speculativeCancelPromise;
}
function startSpeculativeGeneration(){
 speculativeGenerationId=crypto.randomUUID();
 generationAbortController=new AbortController();
 const controller=generationAbortController,generationId=speculativeGenerationId;
 fetch("/api/generate",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(generationRequest("",generationId,true)),signal:controller.signal})
  .then(async response=>{if(!response.ok)throw new Error("Speculative generation failed with HTTP "+response.status);return response.json()})
  .then(async data=>{
   if(speculativeInvalidated||generationId!==speculativeGenerationId)return;
   speculativeData=data;
   await finalizeSpeculativeGeneration();
  })
  .catch(error=>{
   if(speculativeInvalidated||controller.signal.aborted)return;
   speculativeError=error;
   if(intervalElapsed&&!participantStartedWriting)showGenerationFailure(error);
  });
}
async function finalizeSpeculativeGeneration(){
 if(!intervalElapsed||participantStartedWriting||speculativeInvalidated||speculativeFinalizeStarted||!speculativeData)return;
 speculativeFinalizeStarted=true;trialBusy=true;
 // Disable synchronously to prevent typing racing with acceptance/display.
 $("own").disabled=true;modelInputText=$("own").value;
 $("generateRetry").hidden=true;$("status").className="notice transition-notice";$("status").textContent="";
 $("timer").textContent="Preparing optional suggestions...";
 await logEvent("model_input_snapshot",{self_input_to_model:modelInputText,self_input_length:modelInputText.length,relative_ms:elapsed()});
 try{
  const payload={participant_code:$("pid").value.trim(),condition:activeTrial.condition_code,item_id:activeTrial.item_id,generation_id:speculativeGenerationId};
  const response=await fetch("/api/generate/commit",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
  if(!response.ok)throw new Error("Could not commit speculative generation.");
  const data=await response.json();
  speculativeData=null;speculativeGenerationId=null;generationAbortController=null;
  await displayGeneratedSuggestions(data);
 }catch(error){showGenerationFailure(error)}
 finally{trialBusy=false;speculativeFinalizeStarted=false}
}
async function requestGeneration(){
 if(trialSaved||!initialRating||trialBusy)return;
 $("generateRetry").hidden=true;$("status").className="notice transition-notice";$("status").textContent="";
 trialBusy=true;$("timer").textContent="Generating optional suggestions...";
 announce("The 15-second interval is complete. Generating optional suggestions.");
 generationStartedAt=performance.now();modelInputText=$("own").value;
 await logEvent("model_input_snapshot",{self_input_to_model:modelInputText,self_input_length:modelInputText.length,relative_ms:elapsed()});
 try{
  const res=await fetch("/api/generate",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(generationRequest(modelInputText))});
  if(!res.ok)throw new Error("Generation failed with HTTP "+res.status);
  const data=await res.json();
  await displayGeneratedSuggestions(data);
 }catch(error){showGenerationFailure(error)}
 finally{trialBusy=false}
}
async function completeReflectionInterval(guided,waitStart){
 reflectionWaitMs=Math.round(performance.now()-waitStart);
 await logEvent("reflection_interval_completed",{required_seconds:15,actual_wait_ms:reflectionWaitMs,guided_reflection:guided,initial_text_present:Boolean($("own").value.trim()),relative_ms:elapsed()});
 if(participantStartedWriting){await speculativeCancelPromise;await requestGeneration()}
 else if(speculativeError){showGenerationFailure(speculativeError)}
 else{await finalizeSpeculativeGeneration()}
}
async function beginTrial(n){
 if(!sessionStarted||!activeTrial||!taskFinished)return;
 if(reviewMode&&loadedReviewResponse){
  if(initialRating!==n){
   const previous=initialRating;initialRating=n;
   $("status").className="review-mode-notice";
   $("status").textContent="Rating changed from "+previous+" to "+n+". Save the revision to keep this correction.";
  }
  return;
 }
 if(trialStarted!==null){
  if(intervalElapsed||shownAt!==null||trialBusy||trialSaved||n===initialRating)return;
  const previous=initialRating;initialRating=n;
  void logEvent("rating_corrected",{previous_rating:previous,corrected_rating:n,relative_ms:elapsed()});
  await cancelSpeculativeGeneration();
  if(!participantStartedWriting){
   speculativeInvalidated=false;speculativeData=null;speculativeError=null;
   speculativeGenerationId=null;generationAbortController=null;speculativeCancelPromise=Promise.resolve();
   startSpeculativeGeneration();
  }
  $("timer").textContent="Rating updated. Your original 15-second interval continues.";
  announce("Rating updated. The reflection interval has not been restarted.");
  return;
 }
 if(trialBusy||trialSaved)return;
 if(!sessionStarted||!activeTrial||!taskFinished){$("status").textContent="Start a session and finish the assigned task first.";return}
 $("transitionNotice").hidden=true;
 initialRating=n;trialStarted=performance.now();
 document.querySelectorAll('input[name="rating"]').forEach(x=>{x.disabled=false;x.checked=Number(x.value)===n});
 $("own").disabled=false;
 const required=15,guided=CONDITION_INFO[activeTrial.condition_code].guided_reflection,waitStart=performance.now();
 reflectionWaitMs=required*1000;participantStartedWriting=false;speculativeInvalidated=false;intervalElapsed=false;speculativeFinalizeStarted=false;
 speculativeData=null;speculativeError=null;speculativeGenerationId=null;generationAbortController=null;speculativeCancelPromise=Promise.resolve();
 const cueText=guided
  ? "Reflection prompt: consider which actions or information influenced your rating. You may write your optional explanation during this interval."
  : "Please wait for the same interval. You may write your optional explanation; the interface does not prompt reflection on why you gave the rating.";
 $("timer").textContent=cueText+" Time remaining: "+required+" seconds.";
 announce("The 15-second writing and thinking interval has started.");
 void logEvent("rating_submitted",{rating:n,relative_ms:0});
 void logEvent("reflection_interval_started",{required_seconds:required,guided_reflection:guided,relative_ms:elapsed()});
 startSpeculativeGeneration();
 let remaining=required;
 timerHandle=setInterval(()=>{
  remaining--;
  if(remaining>0){$("timer").textContent=cueText+" Time remaining: "+remaining+" seconds.";return}
  clearInterval(timerHandle);timerHandle=null;intervalElapsed=true;
  document.querySelectorAll('input[name="rating"]').forEach(x=>x.disabled=true);
  void completeReflectionInterval(guided,waitStart);
 },1000);
}
$("own").addEventListener("input",()=>{
 if(trialStarted===null||$("own").value.length===0)return;
 if(firstCharacterAt===null){
  firstCharacterAt=performance.now();
  void logEvent("first_character_entered",{time_to_first_character_ms:Math.round(firstCharacterAt-trialStarted),relative_ms:elapsed()});
 }
 if(!participantStartedWriting){
  participantStartedWriting=true;
  cancelSpeculativeGeneration();
  if(intervalElapsed){void (async()=>{await speculativeCancelPromise;await requestGeneration()})()}
 }
});
$("startSession").addEventListener("click",startOrResumeSession);
$("save").addEventListener("click",async()=>{
 if(!activeTrial||initialRating===null||shownAt===null||(!reviewMode&&trialSaved)){
  $("status").textContent="Complete the assigned trial and wait for suggestions before saving.";return;
 }
 if(trialBusy){$("status").textContent="Wait until generation has completed.";return}
 await eventQueue;
 if(eventLoggingFailed){$("status").textContent="At least one event failed to save. Stop this test session and use synthetic data while investigating the issue.";return}
 const selected=candidates.filter((_,i)=>$("candidate-"+i)&&$("candidate-"+i).checked);
 const notSelected=candidates.filter((_,i)=>!$("candidate-"+i)||!$("candidate-"+i).checked);
 const outcomeRatings={};
 for(const [key] of outcomeItems){
  const selectedOutcome=document.querySelector('input[name="outcome-'+key+'"]:checked');
  outcomeRatings[key]=!selectedOutcome?null:(selectedOutcome.value==="NA"?"NA":Number(selectedOutcome.value));
 }
 const original=loadedReviewResponse?loadedReviewResponse.payload:{};
 const payload={
  participant_code:$("pid").value.trim(),condition:activeTrial.condition_code,item_id:activeTrial.item_id,
  item_text:activeItem.title,rating:initialRating,self_input_to_model:modelInputText,
  pre_display_text:$("own").value,final_text:$("finalText").value,
  selected_rationales:selected,not_selected_rationales:notSelected,outcome_ratings:outcomeRatings,
  time_to_first_character_ms:firstCharacterAt===null?(original.time_to_first_character_ms??null):Math.round(firstCharacterAt-trialStarted),
  reflection_wait_ms:reflectionWaitMs,generation_ms:generationMs,elapsed_ms:elapsed(),
  task_actions:reviewMode?(original.task_actions||[]):taskEvents,
  task_duration_ms:reviewMode?(original.task_duration_ms||0):Math.round(performance.now()-taskStarted),
  trial_position:activeTrial.position
 };
 const endpoint=reviewMode?"/api/response/revise":"/api/response";
 $("save").disabled=true;
 try{
  const response=await fetch(endpoint,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
  const data=await response.json().catch(()=>({detail:"unknown error"}));
  if(!response.ok)throw new Error(data.detail||response.statusText||"Response save failed.");
  if(reviewMode){
   await refreshSavedResponses();
   showTrialAtPosition(viewingPosition);
   $("status").className="notice transition-notice notice--success";
   $("status").textContent="Revision "+data.revision_number+" saved. The original response and task history were retained.";
   return;
  }
  trialSaved=true;sessionData=data.session;
  $("save").disabled=true;$("status").textContent="";
  await refreshSavedResponses();
  showTransition(sessionData.complete?"All five trial responses were saved successfully.":"Trial saved. Trial "+(sessionData.next_index+1)+" of 5 is ready.","success");
  loadCurrentTrial();
 }catch(error){
  $("save").disabled=false;
  $("status").className="notice transition-notice notice--error";
  $("status").textContent="Save failed: "+String(error)+". The response was not confirmed as saved.";
 }
});
$("submitFeedback").addEventListener("click",async()=>{
 if(!sessionData||!sessionData.complete){$("feedbackStatus").textContent="Finish all five assigned trials first.";return}
 const answers={
  helpful:$("fbHelpful").value,
  influence:$("fbInfluence").value,
  authenticity:$("fbAuthenticity").value,
  issues:$("fbIssues").value,
  other:$("fbOther").value
 };
 try{
  const response=await fetch("/api/session/feedback",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({participant_code:$("pid").value.trim(),answers})});
  if(!response.ok)throw new Error("Feedback save failed.");
  $("feedbackStatus").className="notice transition-notice notice--success";
  $("feedbackStatus").textContent="Feedback saved. Session complete.";
  $("submitFeedback").disabled=true;
 }catch(error){$("feedbackStatus").className="notice transition-notice notice--error";$("feedbackStatus").textContent=String(error)}
});

$("previousTrial").addEventListener("click",()=>navigateToPosition(viewingPosition-1));
$("nextTrial").addEventListener("click",()=>{
 if(!sessionData)return;
 const target=Math.min(viewingPosition+1,sessionData.next_index,sessionData.schedule.length-1);
 void navigateToPosition(target);
});
$("returnSessionSummary").addEventListener("click",showSessionSummary);
$("reviewResponses").addEventListener("click",()=>{
 if(sessionData&&sessionData.complete)showTrialAtPosition(sessionData.schedule.length-1);
});
$("generateRetry").addEventListener("click",async()=>{if(!trialBusy&&!trialSaved){await requestGeneration()}});
resetItem();
$("taskUI").replaceChildren();
$("trialPanel").hidden=true;
$("sessionFeedback").hidden=true;
$("transitionNotice").hidden=true;
$("sessionComplete").hidden=true;
$("taskDone").disabled=true;
$("sessionFeedback").hidden=true;
