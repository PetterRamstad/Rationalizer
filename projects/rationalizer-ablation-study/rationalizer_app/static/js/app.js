
const items={
 Q1:{title:"The booking process was easy to understand.",scenario:"Fictional travel-booking page.",context:"Usability study of a fictional travel-booking task. Interpret the item in light of the task and displayed process, without assuming experiences not recorded.",task:"Compare the three trip options. Choose an option under NOK 1,500 that allows cancellation until 24 hours before departure or later. Read the selected option's cancellation terms before choosing; do not enter personal or payment details.",goal:"Inspect a cancellation policy and select a qualifying option under the stated budget.",taskType:"booking"},
 Q2:{title:"The information provided was sufficient to make a decision.",scenario:"Fictional library catalogue.",context:"Usability study of a fictional library catalogue task. Interpret the item in light of the information shown and actions actually recorded.",task:"Check the book's availability and pickup details. Reader reviews are optional. Then decide whether to reserve the book or leave the decision open.",goal:"Inspect availability and pickup details, then record a reservation decision.",taskType:"library"},
 Q3:{title:"The next step in the process was clear.",scenario:"Fictional event registration.",context:"Usability study of a fictional event-registration task. Interpret the item in light of the displayed confirmation and actions actually recorded.",task:"Find the next-step instructions on the confirmation page. After reviewing them, decide whether to request another confirmation or keep using the existing link.",goal:"Open the next-step instructions and record a decision about resending.",taskType:"registration"},
 Q4:{title:"The service gave enough feedback about the action taken.",scenario:"Fictional food-ordering page.",context:"Usability study of a fictional food-ordering page. Interpret the item in light of the basket state and feedback displayed after actions.",task:"Add tomato soup to the basket and inspect the basket count and total. You may remove the item to see how the basket updates.",goal:"Add at least one item and inspect the basket summary.",taskType:"basket"},
 Q5:{title:"The instructions made it clear how to complete the task.",scenario:"Fictional online form.",context:"Usability study of a fictional form task. Interpret the item in light of the displayed instructions, validation feedback, and actions actually recorded.",task:"Submit a fictional pickup request using one of the listed locations. Complete the form in any order and use any feedback shown if you need to correct it. Do not enter personal information.",goal:"Submit the form successfully with a listed pickup location.",taskType:"form"}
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
function setExclusiveSelection(buttonSelector, selectedAction){
 const buttons=$("taskUI").querySelectorAll(buttonSelector);
 buttons.forEach(button=>{
  const selected=button.dataset.action===selectedAction;
  button.classList.toggle("is-selected",selected);
  button.setAttribute("aria-pressed",String(selected));
 });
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
 taskStarted=performance.now();taskEvents=[];taskState={basketCount:0,policiesViewed:[],selectedTrip:null,availabilityChecked:false,pickupDetailsChecked:false,libraryDecision:null,registrationDecision:null,basketInspected:false,formSubmitted:false,selectedPickup:""};taskFinished=false;
 $("taskDone").disabled=!activeTrial;$("taskDone").classList.remove("task-continue--ready");$("taskDone").setAttribute("aria-describedby","taskProgressHint");$("taskProgressHint").textContent="As you complete the task actions, this button will become more prominent.";$("taskUI").replaceChildren();
 $("questionArea").hidden=true;$("timer").hidden=true;
 $("own").disabled=true;$("own").value="";$("finalText").value="";$("save").disabled=false;$("finalArea").hidden=true;$("suggestions").replaceChildren();$("suggestions").hidden=true;$("timer").textContent=activeTrial?"Complete the short task, then select a rating.":"Start or resume a session first.";
 $("status").textContent="";$("status").className="notice transition-notice";document.querySelectorAll('input[name="rating"]').forEach(x=>{x.checked=false;x.disabled=true});
 document.querySelectorAll("[data-outcome]").forEach(x=>{x.checked=false});
}
function renderTask(){
 $("taskInstruction").textContent=activeItem.task;
 const surfaces={
 booking:`<div class="metric"><strong>Trip options</strong><p>Oslo to Bergen · 2 nights · One passenger</p><div class="metric trip-option"><strong>Saver · NOK 980</strong><p>Lowest price</p><button data-action="view_policy_saver">Read cancellation terms</button><p id="policySaver" hidden>Non-refundable after purchase.</p><button data-action="select_trip_saver" aria-pressed="false">Select Saver</button></div><div class="metric trip-option"><strong>Standard · NOK 1,200</strong><button data-action="view_policy_standard">Read cancellation terms</button><p id="policyStandard" hidden>Cancellation is permitted until 24 hours before departure.</p><button data-action="select_trip_standard" aria-pressed="false">Select Standard</button></div><div class="metric trip-option"><strong>Flex · NOK 1,450</strong><button data-action="view_policy_flex">Read cancellation terms</button><p id="policyFlex" hidden>Cancellation is permitted until 2 hours before departure.</p><button data-action="select_trip_flex" aria-pressed="false">Select Flex</button></div><p id="tripSelectionStatus" role="status" aria-live="polite"></p></div>`,
 library:`<div class="metric"><strong>Book: Practical Interface Design</strong><p>Author: A. Example · Year: 2024</p><button data-action="check_availability">Check availability</button><p id="availabilityReveal" hidden>Two copies are available.</p><button data-action="check_pickup">Check pickup location</button><p id="pickupReveal" hidden>Pickup: Central Library.</p><button data-action="check_reviews">Look for reader reviews (optional)</button><p id="reviewsReveal" hidden>No reader reviews are available.</p><div class="decision-row"><button type="button" data-action="reserve_book" aria-pressed="false">Reserve this book</button><button type="button" data-action="do_not_reserve_book" aria-pressed="false">Do not reserve yet</button></div><p id="libraryDecisionStatus" role="status" aria-live="polite"></p><p id="reserveReveal" hidden>Reservation decision recorded: reserve this book.</p></div>`,
 registration:`<div class="metric"><strong>Registration confirmation</strong><p>A verification link was sent. The link expires after 30 minutes.</p><button data-action="open_next_steps">Show next-step instructions</button><p id="nextStepsReveal" hidden>Check your inbox for the verification link. It expires 30 minutes after it was sent.</p><p class="muted">After reviewing the instructions, choose what to do next.</p><div class="decision-row"><button type="button" data-action="resend_confirmation" aria-pressed="false">Request another confirmation</button><button type="button" data-action="keep_existing_confirmation" aria-pressed="false">Keep using the existing link</button></div><p id="registrationDecisionStatus" role="status" aria-live="polite"></p><p id="resendReveal" hidden>Decision recorded: request another confirmation.</p></div>`,
 basket:`<div class="metric"><strong>Tomato soup · NOK 89 each</strong><p>Basket count: <strong id="basketCount">0</strong></p><button data-action="add_to_basket">Add tomato soup</button><button data-action="inspect_basket">Inspect basket</button><button id="removeBasket" data-action="remove_from_basket" disabled>Remove one soup</button><div id="basketReveal" hidden><p id="basketSummary">The basket is empty.</p></div></div>`,
 form:`<div class="metric"><strong>Pickup request</strong><label for="pickupSelect">Pickup location <select id="pickupSelect"><option value="">Choose a location</option><option value="central">Central Library</option><option value="west">West Library</option></select></label><p class="muted">Select a location and submit the request.</p><button data-action="submit_form">Submit form</button><p id="formMessage" role="status" aria-live="polite"></p></div>`
 };
 $("taskUI").innerHTML=surfaces[activeItem.taskType];
}
function describeTaskEvents(){
 if(!taskEvents.length)return "Observed task behavior: no interaction actions were recorded before the participant chose to continue.";
 const labels={show_total:"viewed total price",view_cancellation:"opened cancellation policy",continue_booking:"continued to booking",view_policy_saver:"viewed Saver cancellation terms",view_policy_standard:"viewed Standard cancellation terms",view_policy_flex:"viewed Flex cancellation terms",select_trip_saver:"selected Saver",select_trip_standard:"selected Standard",select_trip_flex:"selected Flex",check_availability:"checked availability",check_pickup:"checked pickup location",check_reviews:"looked for reader reviews",reserve_book:"selected reserve",do_not_reserve_book:"decided not to reserve",open_next_steps:"opened next-step instructions",resend_confirmation:"requested another confirmation",keep_existing_confirmation:"kept the existing confirmation",add_to_basket:"added tomato soup",remove_from_basket:"removed one soup",inspect_basket:"inspected the basket",select_pickup_location:"changed pickup location",submit_form:"submitted the form",validation_error:"encountered a required-field validation message",form_submission_success:"submitted successfully"};
 const counts={};for(const e of taskEvents)counts[e.action]=(counts[e.action]||0)+1;
 const observed=Object.entries(counts).map(([action,count])=>(labels[action]||action.replaceAll("_"," "))+" ("+count+(count===1?" time)":" times)")).join("; ");
 const state=[];
 if(activeItem?.taskType==="booking"){if(taskState.policiesViewed?.length)state.push("cancellation terms viewed: "+taskState.policiesViewed.join(", "));if(taskState.selectedTrip)state.push("selected option: "+taskState.selectedTrip);}
 if(activeItem?.taskType==="library"){if(taskState.availabilityChecked)state.push("availability result: two copies available");if(taskState.pickupDetailsChecked)state.push("pickup information viewed: Central Library");if(taskState.libraryDecision)state.push("reservation decision: "+taskState.libraryDecision.replaceAll("_"," "));}
 if(activeItem?.taskType==="registration"&&taskState.registrationDecision)state.push("next-step decision: "+taskState.registrationDecision.replaceAll("_"," "));
 if(activeItem?.taskType==="basket"){state.push("basket count: "+taskState.basketCount+"; basket total: NOK "+(taskState.basketCount*89));if(taskState.basketInspected)state.push("basket summary opened");}
 if(activeItem?.taskType==="form"){if(taskState.selectedPickup)state.push("selected pickup location: "+taskState.selectedPickup.replaceAll("_"," "));state.push("successful submission: "+(taskState.formSubmitted?"yes":"no"));}
 return "Observed task behavior: "+observed+(state.length?"; recorded state: "+state.join("; "):"")+".";
}
function evaluateTaskProgress(){
 const actions=taskEvents.map(e=>e.action);let achieved=false,criteria="";const result_state={};
 if(activeItem?.taskType==="booking"){
  const selected=taskState.selectedTrip,policyAction=selected?"view_policy_"+selected:null;
  const policyEvent=taskEvents.find(e=>e.action===policyAction),selectionEvent=taskEvents.find(e=>e.action==="select_trip_"+selected);
  const inspectedInOrder=Boolean(policyEvent&&selectionEvent&&Number(policyEvent.relative_ms)<=Number(selectionEvent.relative_ms));
  achieved=Boolean((selected==="standard"||selected==="flex")&&inspectedInOrder);
  criteria="opened the selected option's cancellation terms before selecting Standard or Flex";
  result_state.selected_trip=selected||null;result_state.policies_viewed=[...(taskState.policiesViewed||[])];result_state.selected_policy_opened_before_selection=inspectedInOrder;
 }
 if(activeItem?.taskType==="library"){achieved=Boolean(taskState.availabilityChecked&&taskState.pickupDetailsChecked&&taskState.libraryDecision);criteria="checked availability and pickup details, then recorded a reservation decision";result_state.availability_checked=Boolean(taskState.availabilityChecked);result_state.pickup_details_checked=Boolean(taskState.pickupDetailsChecked);result_state.decision=taskState.libraryDecision||null;}
 if(activeItem?.taskType==="registration"){achieved=Boolean(actions.includes("open_next_steps")&&taskState.registrationDecision);criteria="opened next-step instructions and recorded a resend decision";result_state.next_steps_opened=actions.includes("open_next_steps");result_state.decision=taskState.registrationDecision||null;}
 if(activeItem?.taskType==="basket"){achieved=Boolean(actions.includes("add_to_basket")&&taskState.basketInspected);criteria="added at least one item and opened the basket summary";result_state.basket_count=taskState.basketCount;result_state.basket_total_nok=taskState.basketCount*89;result_state.basket_inspected=Boolean(taskState.basketInspected);result_state.additions=actions.filter(action=>action==="add_to_basket").length;result_state.removals=actions.filter(action=>action==="remove_from_basket").length;}
 if(activeItem?.taskType==="form"){achieved=Boolean(taskState.formSubmitted);criteria="submitted the form successfully with a listed pickup location";result_state.selected_pickup=taskState.selectedPickup||null;result_state.form_submitted=Boolean(taskState.formSubmitted);result_state.validation_error_observed=actions.includes("validation_error");}
 return {goal_criteria:criteria,goal_achieved:achieved,goal_status:achieved?"observed_achieved":"not_observed",result_state};
}
function updateTaskContinueState(){
 if(taskFinished||!activeTrial)return;
 const achieved=evaluateTaskProgress().goal_achieved;
 $("taskDone").classList.toggle("task-continue--ready",achieved);
 $("taskProgressHint").textContent=achieved
  ? "The task completion criteria are met. Continue to rating when ready."
  : "As you complete the task actions, this button will become more prominent.";
}
async function recordTaskAction(action,extra={}){
 const event={action,relative_ms:taskStarted===null?null:Math.round(performance.now()-taskStarted),...extra};
 taskEvents.push(event);
 updateTaskContinueState();
 await logEvent("task_action",event);
}
function renderItem(){
 if(!activeTrial){activeItem=null;$("title").textContent="No active trial";$("scenario").textContent="Start or resume the session to load its assigned trial.";$("taskInstruction").textContent="";$("taskUI").replaceChildren();resetItem();return}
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
 const map={show_total:["totalReveal"],view_cancellation:["cancelReveal"],continue_booking:["bookingReveal"],view_policy_saver:["policySaver"],view_policy_standard:["policyStandard"],view_policy_flex:["policyFlex"],check_availability:["availabilityReveal"],check_pickup:["pickupReveal"],check_reviews:["reviewsReveal"],reserve_book:["reserveReveal"],open_next_steps:["nextStepsReveal"],resend_confirmation:["resendReveal"]};
 let basket=0,formSubmitted=false,pickup="",selectedTrip=null,libraryDecision=null,registrationDecision=null,basketInspected=false,policiesViewed=[];
 for(const action of actions||[]){
  (map[action.action]||[]).forEach(id=>{if($(id))$(id).hidden=false});
  if(action.action==="add_to_basket")basket++;
  if(action.action==="remove_from_basket")basket=Math.max(0,basket-1);
  if(action.action==="select_pickup_location"){pickup=action.selected_value==="none"?"":action.selected_value;taskState.selectedPickup=pickup;}
  if(action.action==="submit_form")formSubmitted=Boolean(action.pickup_selected);
  if(action.action==="form_submission_success")formSubmitted=true;
  if(action.action.startsWith("view_policy_"))policiesViewed.push(action.action.replace("view_policy_",""));
  if(action.action.startsWith("select_trip_"))selectedTrip=action.action.replace("select_trip_","");
  if(action.action==="check_availability")taskState.availabilityChecked=true;
  if(action.action==="check_pickup")taskState.pickupDetailsChecked=true;
  if(action.action==="reserve_book")libraryDecision="reserve";
  if(action.action==="do_not_reserve_book")libraryDecision="do_not_reserve";
  if(action.action==="resend_confirmation")registrationDecision="resend";
  if(action.action==="keep_existing_confirmation")registrationDecision="keep_existing";
  if(action.action==="inspect_basket")basketInspected=true;
 }
 taskState.basketCount=basket;taskState.selectedTrip=selectedTrip;taskState.policiesViewed=[...new Set(policiesViewed)];taskState.libraryDecision=libraryDecision;taskState.registrationDecision=registrationDecision;taskState.basketInspected=basketInspected;taskState.formSubmitted=formSubmitted;
 if($("basketCount"))$("basketCount").textContent=String(basket);
 if($("removeBasket"))$("removeBasket").disabled=basket<=0;
 if($("basketReveal")&&basketInspected)$("basketReveal").hidden=false;
 if($("basketSummary"))$("basketSummary").textContent="Basket contains "+basket+" item"+(basket===1?"":"s")+". Total: NOK "+(basket*89)+".";
 if($("pickupSelect"))$("pickupSelect").value=pickup;
 if($("formMessage")&&formSubmitted)$("formMessage").textContent="Form submitted successfully.";
 if($("tripSelectionStatus")&&selectedTrip){$("tripSelectionStatus").textContent="Selected option: "+selectedTrip+".";setExclusiveSelection('[data-action^="select_trip_"]',"select_trip_"+selectedTrip);}
 if($("libraryDecisionStatus")&&libraryDecision){$("libraryDecisionStatus").textContent=libraryDecision==="reserve"?"Decision recorded: reserve this book.":"Decision recorded: do not reserve yet.";setExclusiveSelection('[data-action="reserve_book"], [data-action="do_not_reserve_book"]',libraryDecision==="reserve"?"reserve_book":"do_not_reserve_book");if($("reserveReveal"))$("reserveReveal").hidden=libraryDecision!=="reserve";}
 if($("registrationDecisionStatus")&&registrationDecision){$("registrationDecisionStatus").textContent=registrationDecision==="resend"?"Decision recorded: request another confirmation.":"Decision recorded: keep using the existing link.";setExclusiveSelection('[data-action="resend_confirmation"], [data-action="keep_existing_confirmation"]',registrationDecision==="resend"?"resend_confirmation":"keep_existing_confirmation");if($("resendReveal"))$("resendReveal").hidden=registrationDecision!=="resend";}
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
  const response=await fetch("/api/session/start",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({participant_code:code})});
  if(!response.ok)throw new Error("Could not start/resume session.");
  sessionData=await response.json();sessionStarted=true;
  const conditionResponse=await fetch("/api/conditions?participant_code="+encodeURIComponent(code));
  if(!conditionResponse.ok)throw new Error("Could not load the current trial cue.");
  CONDITION_INFO=await conditionResponse.json();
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
 const action=button.dataset.action;let extra={};
 const option=action.startsWith("view_policy_")?action.replace("view_policy_",""):action.startsWith("select_trip_")?action.replace("select_trip_",""):null;
 if(action.startsWith("view_policy_")){taskState.policiesViewed=taskState.policiesViewed||[];if(!taskState.policiesViewed.includes(option))taskState.policiesViewed.push(option);const id={saver:"policySaver",standard:"policyStandard",flex:"policyFlex"}[option];if($(id))$(id).hidden=false;extra={trip_option:option};}
 if(action.startsWith("select_trip_")){taskState.selectedTrip=option;setExclusiveSelection('[data-action^="select_trip_"]',action);const details={saver:{price_nok:980,cancellation:"non_refundable"},standard:{price_nok:1200,cancellation:"24_hours_before"},flex:{price_nok:1450,cancellation:"2_hours_before"}};extra={selected_option:option,...details[option]};$("tripSelectionStatus").textContent="Selected option: "+option+".";}
 if(action==="check_availability"){taskState.availabilityChecked=true;$("availabilityReveal").hidden=false;extra={availability_result:"two_copies"};}
 if(action==="check_pickup"){taskState.pickupDetailsChecked=true;$("pickupReveal").hidden=false;extra={pickup_location:"Central Library"};}
 if(action==="check_reviews")$("reviewsReveal").hidden=false;
 if(action==="reserve_book"||action==="do_not_reserve_book"){const reserve=action==="reserve_book";taskState.libraryDecision=reserve?"reserve":"do_not_reserve";setExclusiveSelection('[data-action="reserve_book"], [data-action="do_not_reserve_book"]',action);$("libraryDecisionStatus").textContent=reserve?"Decision recorded: reserve this book.":"Decision recorded: do not reserve yet.";extra={decision:taskState.libraryDecision};}
 if(action==="open_next_steps")$("nextStepsReveal").hidden=false;
 if(action==="resend_confirmation"||action==="keep_existing_confirmation"){const resend=action==="resend_confirmation";taskState.registrationDecision=resend?"resend":"keep_existing";setExclusiveSelection('[data-action="resend_confirmation"], [data-action="keep_existing_confirmation"]',action);$("registrationDecisionStatus").textContent=resend?"Decision recorded: request another confirmation.":"Decision recorded: keep using the existing link.";extra={decision:taskState.registrationDecision};}
 if(action==="add_to_basket"){taskState.basketCount++;$("basketCount").textContent=String(taskState.basketCount);if($("removeBasket"))$("removeBasket").disabled=false;if(taskState.basketInspected)$("basketSummary").textContent="Basket contains "+taskState.basketCount+" item"+(taskState.basketCount===1?"":"s")+". Total: NOK "+(taskState.basketCount*89)+".";extra={basket_count:taskState.basketCount,basket_total_nok:taskState.basketCount*89};}
 if(action==="remove_from_basket"){taskState.basketCount=Math.max(0,taskState.basketCount-1);$("basketCount").textContent=String(taskState.basketCount);$("removeBasket").disabled=taskState.basketCount===0;if(taskState.basketInspected)$("basketSummary").textContent="Basket contains "+taskState.basketCount+" item"+(taskState.basketCount===1?"":"s")+". Total: NOK "+(taskState.basketCount*89)+".";extra={basket_count:taskState.basketCount,basket_total_nok:taskState.basketCount*89};}
 if(action==="inspect_basket"){taskState.basketInspected=true;$("basketReveal").hidden=false;$("basketSummary").textContent="Basket contains "+taskState.basketCount+" item"+(taskState.basketCount===1?"":"s")+". Total: NOK "+(taskState.basketCount*89)+".";extra={basket_count:taskState.basketCount,basket_total_nok:taskState.basketCount*89};}
 if(action==="submit_form"){const pickup=$("pickupSelect").value;taskState.selectedPickup=pickup||"";extra={pickup_selected:Boolean(pickup),selected_value:pickup||"none"};await recordTaskAction("submit_form",extra);if(!pickup){$("formMessage").textContent="Please select a pickup location.";await recordTaskAction("validation_error",{field:"pickup_location"});}else{taskState.formSubmitted=true;$("formMessage").textContent="Form submitted successfully.";await recordTaskAction("form_submission_success",{selected_value:pickup});}return;}
 await recordTaskAction(action,extra);
});
$("taskUI").addEventListener("change",async(event)=>{if(event.target.id==="pickupSelect"&&!taskFinished){taskState.selectedPickup=event.target.value||"";await recordTaskAction("select_pickup_location",{selected_value:event.target.value||"none"});}});
$("taskDone").addEventListener("click",async()=>{
 if(taskFinished)return;
 taskFinished=true;
 $("taskDone").disabled=true;
 $("taskDone").classList.remove("task-continue--ready");
 $("taskDone").textContent="Task completed ✓";
 $("taskUI").querySelectorAll("button,select").forEach(el=>el.disabled=true);
 document.querySelectorAll('input[name="rating"]').forEach(x=>x.disabled=false);
 const summary=describeTaskEvents(),progress=evaluateTaskProgress();
 await logEvent("task_completed",{task_type:activeItem.taskType,actions:taskEvents,behavior_summary:summary,participant_advanced:true,...progress,relative_ms:Math.round(performance.now()-taskStarted)});
 $("questionArea").hidden=false;$("timer").hidden=false;$("timer").textContent="Task recorded. Select a rating; the explanation is optional.";$("title").focus();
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
 // Do not let a stalled cancellation endpoint block the participant forever.
 speculativeCancelPromise=Promise.race([
  fetch("/api/generate/cancel",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)})
   .then(response=>{if(!response.ok)throw new Error("Could not cancel speculative generation.");return response.json()}),
  new Promise((_,reject)=>setTimeout(()=>reject(new Error("Speculative cancellation timed out")),4000))
 ]).catch(error=>{console.error("speculative generation cancellation failed",error);});
 return speculativeCancelPromise;
}
function startSpeculativeGeneration(){
 // Generation is speculative during the fixed reflection interval. Keep its
 // result pending until the interval ends so suggestions never appear early.
 speculativeGenerationId=crypto.randomUUID();
 generationAbortController=new AbortController();
 const controller=generationAbortController,generationId=speculativeGenerationId;
 fetch("/api/generate",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(generationRequest("",generationId,true)),signal:controller.signal})
  .then(async response=>{
   if(!response.ok)throw new Error("Speculative generation failed with HTTP "+response.status);
   return response.json();
  })
  .then(data=>{
   if(speculativeInvalidated||generationId!==speculativeGenerationId)return;
   speculativeData=data;
   if(intervalElapsed&&!participantStartedWriting)void finalizeSpeculativeGeneration();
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
  const controller=new AbortController();
  const timeout=setTimeout(()=>controller.abort(),45000);
  let res;
  try{
   res=await fetch("/api/generate",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(generationRequest(modelInputText)),signal:controller.signal});
   if(!res.ok)throw new Error("Generation failed with HTTP "+res.status);
   const data=await res.json();
   await displayGeneratedSuggestions(data);
  }finally{clearTimeout(timeout)}
 }catch(error){showGenerationFailure(error)}
 finally{trialBusy=false}
}
async function completeReflectionInterval(guided,waitStart){
 reflectionWaitMs=Math.round(performance.now()-waitStart);
 intervalElapsed=true;
 await logEvent("reflection_interval_completed",{required_seconds:15,actual_wait_ms:reflectionWaitMs,guided_reflection:guided,initial_text_present:Boolean($("own").value.trim()),relative_ms:elapsed()});
 if(participantStartedWriting){
  // Typing intentionally invalidates the empty-input speculative request.
  // Wait for cancellation before requesting suggestions grounded in the text.
  await speculativeCancelPromise;
  await requestGeneration();
 }else if(speculativeError){
  showGenerationFailure(speculativeError);
 }else if(speculativeData){
  await finalizeSpeculativeGeneration();
 }else{
  // The speculative request has not returned by the end of the fixed interval.
  // Do not leave the participant waiting indefinitely: cancel/discard it and
  // issue a normal generation request for the same rating and current input.
  $("own").disabled=true;
  $("timer").textContent="The reflection interval has ended. Starting optional suggestions…";
  announce("The reflection interval has ended. Starting optional suggestions.");
  await cancelSpeculativeGeneration();
  speculativeGenerationId=null;
  generationAbortController=null;
  speculativeData=null;
  speculativeError=null;
  speculativeInvalidated=false;
  speculativeCancelPromise=Promise.resolve();
  await requestGeneration();
 }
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
  // A participant's own text takes precedence over the speculative
  // empty-input request. If the interval has already ended, regenerate now.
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
