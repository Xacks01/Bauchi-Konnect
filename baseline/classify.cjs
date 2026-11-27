const matchWaste=value=>/\b(waste|rubbish|garbage|refuse|shara)\b/i.test(value);
function classify(value){
  if(matchWaste(value))return 'Waste collection';
  if(/\b(drainage|drain|ambaliya|magudana)\b/i.test(value))return 'Drainage';
  if(/\b(road|roads|pothole|hanya|titi)\b/i.test(value))return 'Roads';
  if(/\b(water|ruwa)\b/i.test(value))return 'Water supply';
  if(/\b(streetlight|street light|fitila)\b/i.test(value))return 'Street lighting';
  return 'Needs review';
}
if(require.main===module){
  const reports=JSON.parse(require('node:fs').readFileSync(0,'utf8'));
  process.stdout.write(JSON.stringify(reports.map(classify)));
}
module.exports=classify;
