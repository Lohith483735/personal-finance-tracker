const form=document.getElementById("transaction");
const cancel=document.getElementById("cancel-edit");
document.querySelectorAll(".edit").forEach(button=>button.addEventListener("click",()=>{
 const row=JSON.parse(button.dataset.row);
 for(const key of ["id","day","kind","category","note"]) form.elements[key].value=row[key];
 form.elements.amount.value=(row.amount/100).toFixed(2);
 document.getElementById("save-label").textContent="Update transaction";
 cancel.hidden=false;form.scrollIntoView({behavior:"smooth"});
}));
cancel.addEventListener("click",()=>{form.reset();form.elements.id.value="";cancel.hidden=true;document.getElementById("save-label").textContent="Save transaction";});
document.querySelectorAll("form.inline").forEach(f=>f.addEventListener("submit",e=>{if(!confirm("Delete this transaction?"))e.preventDefault();}));
const data=JSON.parse(document.getElementById("chart-data").textContent);
if(window.Chart && Object.keys(data).length){new Chart(document.getElementById("expense-chart"),{type:"doughnut",data:{labels:Object.keys(data),datasets:[{data:Object.values(data).map(v=>v/100)}]},options:{responsive:true,maintainAspectRatio:false}});}
