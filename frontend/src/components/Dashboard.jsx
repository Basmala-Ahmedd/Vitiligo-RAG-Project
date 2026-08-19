import React, { useState } from 'react';
import { 
  Globe2, 
  Users, 
  Activity, 
  Pill, 
  TrendingUp, 
  ShieldCheck, 
  Stethoscope,
  ChevronRight,
  Info,
  Layers,
  Sparkles
} from 'lucide-react';

export default function Dashboard() {
  const [activeTab, setActiveTab] = useState('epidemiology');

  const kpis = [
    { title: "Global Prevalence", value: "0.36% – 0.40%", sub: "Physician-diagnosed (Lancet / JEADV)", icon: Globe2, color: "text-sky-600", bg: "bg-sky-500/10", border: "border-sky-200/60" },
    { title: "Sex Distribution", value: "1 : 1 Ratio", sub: "50% Female : 49% Male (Equal)", icon: Users, color: "text-indigo-600", bg: "bg-indigo-500/10", border: "border-indigo-200/60" },
    { title: "Childhood Onset", value: "~50% <20y", sub: "Peak diagnosis at 20–40 years", icon: Activity, color: "text-amber-600", bg: "bg-amber-500/10", border: "border-amber-200/60" },
    { title: "Non-Segmental", value: "85% – 90%", sub: "Bilateral, autoimmune linked", icon: ShieldCheck, color: "text-emerald-600", bg: "bg-emerald-500/10", border: "border-emerald-200/60" }
  ];

  const regionalData = [
    { region: "West Asia & Middle East (Jordan, KSA)", prevalence: "0.77%", width: "77%", color: "from-sky-500 to-blue-600" },
    { region: "South Asia (India, Nepal, Bangladesh)", prevalence: "0.52%", width: "52%", color: "from-indigo-500 to-indigo-600" },
    { region: "Central Europe (Poland, Romania)", prevalence: "0.52%", width: "52%", color: "from-teal-500 to-emerald-600" },
    { region: "North America (USA, Canada)", prevalence: "0.33%", width: "33%", color: "from-slate-400 to-slate-500" },
    { region: "East Asia (China, South Korea)", prevalence: "0.12%", width: "12%", color: "from-slate-300 to-slate-400" },
  ];

  const therapeutics = [
    {
      category: "FDA / EMA Approved",
      status: "First-Line Targeted",
      badge: "bg-emerald-50 text-emerald-700 border-emerald-200",
      items: [
        {
          name: "Ruxolitinib 1.5% Cream (Opzelura)",
          type: "Topical JAK1 / JAK2 Inhibitor",
          details: "Approved for Non-segmental vitiligo (age ≥ 12) on up to 10% BSA. Thin layer BID.",
          pill: "FDA Approved 2022"
        }
      ]
    },
    {
      category: "Standard Guidelines Care",
      status: "Consensus Protocols",
      badge: "bg-sky-50 text-sky-700 border-sky-200",
      items: [
        {
          name: "Potent / Ultra-Potent TCS",
          type: "Clobetasol / Mometasone",
          details: "First-line for limited body lesions. Apply once daily (15 days/month discontinuous scheme).",
          pill: "BAD / JEADV Grade A"
        },
        {
          name: "Topical Calcineurin (TCI)",
          type: "Tacrolimus 0.1% / Pimecrolimus",
          details: "Preferred for face, neck, and delicate areas to avoid skin atrophy.",
          pill: "Steroid-Sparing"
        },
        {
          name: "Narrowband UVB (311 nm)",
          type: "Total Body or Handheld Light",
          details: "Gold standard for active (>10% BSA) or spreading disease. 2-3 sessions weekly.",
          pill: "Phototherapy"
        }
      ]
    },
    {
      category: "Emerging Pipeline & Surgery",
      status: "Phase 3 / Cellular",
      badge: "bg-purple-50 text-purple-700 border-purple-200",
      items: [
        {
          name: "Ritlecitinib (Oral JAK3/TEC)",
          type: "Pfizer - Phase 3",
          details: "Systemic disease control for active non-segmental progression.",
          pill: "Oral Pipeline"
        },
        {
          name: "Povorcitinib (Oral JAK1)",
          type: "Incyte - Phase 3",
          details: "Selective systemic JAK1 inhibition targeting total body repigmentation.",
          pill: "Clinical Trials"
        },
        {
          name: "Cellular Grafting (MKTP)",
          type: "Melanocyte Transfer",
          details: "Indicated for stable segmental/focal vitiligo inactive for ≥ 12 months.",
          pill: "Surgical Standard"
        }
      ]
    }
  ];

  return (
    <div className="flex-1 overflow-y-auto p-5 space-y-5 bg-slate-50/50">
      
      {/* Top Banner */}
      <div className="bg-white p-4.5 rounded-2xl border border-slate-200 shadow-2xs flex items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-base font-extrabold text-slate-900 tracking-tight">Clinical & Epidemiological Hub</h2>
            <span className="bg-sky-50 text-sky-700 border border-sky-200 text-[10px] font-bold px-2 py-0.5 rounded-full">v2024.1 Unified Data</span>
          </div>
          <p className="text-[11px] text-slate-500 mt-0.5 font-medium">Evidence synthesis from JEADV Consensus, Lancet Public Health, BAD, and FDA Clinical Reviews.</p>
        </div>

        {/* Tab Toggle */}
        <div className="flex bg-slate-100 p-1 rounded-xl border border-slate-200 shrink-0">
          <button 
            onClick={() => setActiveTab('epidemiology')}
            className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all ${activeTab === 'epidemiology' ? 'bg-white text-slate-900 shadow-2xs' : 'text-slate-500 hover:text-slate-800'}`}
          >
            Prevalence
          </button>
          <button 
            onClick={() => setActiveTab('therapeutics')}
            className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all ${activeTab === 'therapeutics' ? 'bg-white text-slate-900 shadow-2xs' : 'text-slate-500 hover:text-slate-800'}`}
          >
            Therapeutics
          </button>
        </div>
      </div>

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-2 xl:grid-cols-4 gap-3.5">
        {kpis.map((kpi, index) => {
          const Icon = kpi.icon;
          return (
            <div key={index} className={`bg-white p-4 rounded-2xl border ${kpi.border} shadow-2xs hover:shadow-xs transition-all`}>
              <div className="flex items-center justify-between">
                <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">{kpi.title}</span>
                <div className={`p-1.5 rounded-lg ${kpi.bg}`}>
                  <Icon className={`w-3.5 h-3.5 ${kpi.color}`} />
                </div>
              </div>
              <div className="text-xl font-black text-slate-900 mt-1.5">{kpi.value}</div>
              <div className="text-[10px] text-slate-400 font-medium truncate mt-0.5">{kpi.sub}</div>
            </div>
          );
        })}
      </div>

      {activeTab === 'epidemiology' ? (
        <div className="grid grid-cols-1 xl:grid-cols-12 gap-4">
          
          {/* Regional Prevalence */}
          <div className="xl:col-span-7 bg-white p-5 rounded-2xl border border-slate-200 shadow-2xs space-y-3.5">
            <div className="flex items-center justify-between">
              <h3 className="text-xs font-extrabold text-slate-800 flex items-center gap-2">
                <TrendingUp className="w-4 h-4 text-sky-600" /> Regional Lifetime Prevalence (Lancet / JEADV)
              </h3>
              <span className="text-[10px] font-bold text-slate-400">Random-Effects</span>
            </div>

            <div className="space-y-3 pt-1">
              {regionalData.map((item, idx) => (
                <div key={idx} className="space-y-1">
                  <div className="flex justify-between text-xs font-bold text-slate-700">
                    <span className="truncate pr-2">{item.region}</span>
                    <span className="text-slate-900">{item.prevalence}</span>
                  </div>
                  <div className="h-2 w-full bg-slate-100 rounded-full overflow-hidden">
                    <div className={`h-full rounded-full bg-gradient-to-r ${item.color}`} style={{ width: item.width }}></div>
                  </div>
                </div>
              ))}
            </div>

            <div className="bg-sky-50/70 p-3 rounded-xl border border-sky-100 flex items-start gap-2.5 text-[11px] text-sky-800 font-medium mt-3">
              <Info className="w-4 h-4 text-sky-600 shrink-0 mt-0.5" />
              <span>Higher prevalence in darker skin phototypes relates to stark contrast and higher diagnosis awareness.</span>
            </div>
          </div>

          {/* Subtypes Classification */}
          <div className="xl:col-span-5 bg-white p-5 rounded-2xl border border-slate-200 shadow-2xs space-y-3">
            <h3 className="text-xs font-extrabold text-slate-800 flex items-center gap-2">
              <Layers className="w-4 h-4 text-indigo-600" /> Subtypes Taxonomy
            </h3>

            <div className="space-y-2.5">
              <div className="p-3 rounded-xl bg-slate-50 border border-slate-100 space-y-1">
                <div className="flex justify-between items-center text-xs font-extrabold text-slate-800">
                  <span>Non-Segmental (NSV)</span>
                  <span className="text-sky-600">85 - 90%</span>
                </div>
                <p className="text-[10px] text-slate-500 font-medium">Bilateral, progressive, strong autoimmune association (Thyroid/Anti-TPO).</p>
              </div>

              <div className="p-3 rounded-xl bg-slate-50 border border-slate-100 space-y-1">
                <div className="flex justify-between items-center text-xs font-extrabold text-slate-800">
                  <span>Segmental Vitiligo (SV)</span>
                  <span className="text-amber-600">5 - 15%</span>
                </div>
                <p className="text-[10px] text-slate-500 font-medium">Unilateral dermatomal loss, rapid onset, early spontaneous stabilization.</p>
              </div>

              <div className="p-3 rounded-xl bg-slate-50 border border-slate-100 space-y-1">
                <div className="flex justify-between items-center text-xs font-extrabold text-slate-800">
                  <span>Mixed & Unclassified</span>
                  <span className="text-teal-600">&lt; 5%</span>
                </div>
                <p className="text-[10px] text-slate-500 font-medium">Focal macules evolving over time, or coexistence of SV and NSV.</p>
              </div>
            </div>
          </div>

        </div>
      ) : (
        /* Therapeutics Matrix */
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {therapeutics.map((col, cIdx) => (
            <div key={cIdx} className="bg-white p-4.5 rounded-2xl border border-slate-200 shadow-2xs space-y-3">
              <div className="flex items-center justify-between pb-2 border-b border-slate-100">
                <h3 className="text-[11px] font-extrabold text-slate-800 uppercase tracking-wider">{col.category}</h3>
                <span className={`text-[9px] font-bold px-2 py-0.5 rounded-full border ${col.badge}`}>{col.status}</span>
              </div>

              <div className="space-y-2.5">
                {col.items.map((item, iIdx) => (
                  <div key={iIdx} className="p-3 rounded-xl bg-slate-50/70 border border-slate-100 hover:bg-white hover:border-slate-200 transition-all space-y-1">
                    <div className="text-xs font-extrabold text-slate-900">{item.name}</div>
                    <div className="text-[10px] font-bold text-sky-700">{item.type}</div>
                    <p className="text-[10px] text-slate-500 font-medium leading-relaxed">{item.details}</p>
                    <span className="inline-block bg-white text-slate-600 border border-slate-200 text-[9px] font-bold px-1.5 py-0.5 rounded mt-1">{item.pill}</span>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}

    </div>
  );
}