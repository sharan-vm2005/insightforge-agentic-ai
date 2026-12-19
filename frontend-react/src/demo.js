export const demoReport = {
  id:'demo-example', query:'Analyze sales performance and opportunities using the sample EV sales dataset.',
  title:'Sample EV sales intelligence', status:'completed', execution_mode:'demo',
  execution_time:0, evidence_count:1, revision_count:0, support_rate:50, created_at:'2026-12-13T12:00:00Z',
  report_data:{
    title:'Sample EV sales intelligence',
    executive_summary:'This illustrative report uses synthetic EV sales data. The ten sample records total 185,000 units, with five states and four manufacturers represented. These figures describe the sample, not the Indian EV market.',
    market_overview:'No current market research was performed in demo mode. The sample cannot establish market size or growth.',
    competitor_analysis:'The named companies are represented in the synthetic dataset. Record counts do not establish market share.',
    data_analysis:'The synthetic dataset contains 10 records and four columns, with no missing values or duplicate records.',
    opportunities:['Collect a larger, representative dataset before comparing regional performance.','Add period and unit-price fields to support trend analysis.'],
    risks:['Small sample size limits generalization.','Currency is unspecified in the source data.'],
    recommendations:['Validate sample totals against original transaction records.','Calculate grouped sales totals with a representative dataset.'],
    limitations:['Demonstration data only. No live agents, search tools or fact-checking models ran.'],
    citations:[{evidence_id:'demo-source',title:'Synthetic dataset example — no external URL',url:''}]
  },
  citation_labels:{'demo-source':'E1'},
  fact_check_data:{verified_claims:[
    {claim_id:'c1',statement:'The sample contains ten observations.',status:'supported',evidence_ids:['demo-source'],explanation:'Illustrative verdict based on the known synthetic data.'},
    {claim_id:'c2',statement:'The sample represents the entire EV market.',status:'uncertain',evidence_ids:[],explanation:'The sample is too small and its sampling design is unknown.'}
  ],requires_revision:false},
  data_analysis:{rows:10,columns:4,column_names:['state','company','units_sold','revenue'],summary:'10 records across four fields; all numbers are synthetic.',metrics:{total_missing_values:0,duplicate_rows:0,numeric_statistics:{units_sold:{sum:185000,mean:18500,median:17000,min:11000,max:32000},revenue:{sum:2775000000,mean:277500000,median:255000000,min:165000000,max:480000000}},categorical_statistics:{state:{unique_values:5,top_values:{Karnataka:2,Maharashtra:2,'Tamil Nadu':2,Delhi:2,Gujarat:2}},company:{unique_values:4,top_values:{'Tata Motors':4,'MG Motor':2,Hyundai:2,Mahindra:2}}}},insights:['The dataset has 10 rows and 4 columns.','Regional and company-level grouped totals are not included in the descriptive metrics.']},
  agent_logs:['Demo mode — no actual workflow executed.'], errors:[]
};
export function reportSummary(r) {
 const {id,query,title,status,execution_mode,execution_time,evidence_count,revision_count,support_rate,created_at}=r;
 return {id,query,title,status,execution_mode,execution_time,evidence_count,revision_count,support_rate,created_at};
}
