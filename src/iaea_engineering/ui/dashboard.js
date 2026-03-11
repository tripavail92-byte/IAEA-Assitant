const filtersForm = document.getElementById('filtersForm');
const cardTotal = document.getElementById('cardTotal');
const cardReviewRequired = document.getElementById('cardReviewRequired');
const cardBlocked = document.getElementById('cardBlocked');
const cardSpecialistReview = document.getElementById('cardSpecialistReview');
const listResults = document.getElementById('listResults');
const summaryText = document.getElementById('summaryText');
const pageText = document.getElementById('pageText');
const emptyState = document.getElementById('emptyState');
const prevPage = document.getElementById('prevPage');
const nextPage = document.getElementById('nextPage');
const detailPlaceholder = document.getElementById('detailPlaceholder');
const detailContent = document.getElementById('detailContent');
const detailSubtitle = document.getElementById('detailSubtitle');
const detailActions = document.getElementById('detailActions');
const viewJsonLink = document.getElementById('viewJsonLink');
const downloadPdfLink = document.getElementById('downloadPdfLink');
const requestSummary = document.getElementById('requestSummary');
const normalizedContext = document.getElementById('normalizedContext');
const decisionOutcome = document.getElementById('decisionOutcome');
const ruleDrilldown = document.getElementById('ruleDrilldown');

let currentPage = 1;
let totalPages = 0;
let selectedDecisionId = null;

function formatValue(value) {
  if (value === null || value === undefined || value === '') {
    return 'none';
  }
  if (Array.isArray(value)) {
    return value.length ? value.join(', ') : 'none';
  }
  return String(value);
}

function createKeyValueCard(label, value) {
  const card = document.createElement('dl');
  card.className = 'kvCard';
  card.innerHTML = `<dt>${label}</dt><dd>${formatValue(value)}</dd>`;
  return card;
}

function buildParams(page) {
  return buildScopedParams(page);
}

function buildScopedParams(page, overrides = {}, excludedKeys = []) {
  const params = new URLSearchParams();
  const formData = new FormData(filtersForm);
  for (const [key, value] of formData.entries()) {
    if (value && !excludedKeys.includes(key)) {
      params.set(key, value);
    }
  }
  for (const [key, value] of Object.entries(overrides)) {
    if (value === null || value === undefined || value === '') {
      params.delete(key);
    } else {
      params.set(key, String(value));
    }
  }
  params.set('page', String(page));
  return params;
}

async function loadPage(page) {
  const response = await fetch(`/audit?${buildParams(page).toString()}`);
  const payload = await response.json();
  currentPage = payload.page;
  totalPages = payload.total_pages;
  renderList(payload);
  await renderSummaryCards(payload.total_count);
  if (selectedDecisionId) {
    const stillVisible = payload.items.some((item) => item.decision_id === selectedDecisionId);
    if (!stillVisible) {
      await loadDetail(payload.items[0]?.decision_id || null);
    } else {
      highlightSelected();
    }
  } else if (payload.items.length) {
    await loadDetail(payload.items[0].decision_id);
  } else {
    await loadDetail(null);
  }
}

async function renderSummaryCards(totalCount) {
  cardTotal.textContent = String(totalCount);

  const [reviewRequired, blocked, specialist] = await Promise.all([
    fetchCountForPosture('review_required'),
    fetchCountForPosture('blocked'),
    fetchCountForPosture('specialist_review_required'),
  ]);

  cardReviewRequired.textContent = String(reviewRequired);
  cardBlocked.textContent = String(blocked);
  cardSpecialistReview.textContent = String(specialist);
}

async function fetchCountForPosture(governanceState) {
  const params = buildScopedParams(1, { governance_state: governanceState, page_size: 1 }, ['governance_state']);
  const response = await fetch(`/audit?${params.toString()}`);
  const payload = await response.json();
  return payload.total_count;
}

function renderList(payload) {
  summaryText.textContent = `${payload.total_count} audit records`;
  pageText.textContent = payload.total_pages ? `Page ${payload.page} of ${payload.total_pages}` : 'No pages';
  prevPage.disabled = payload.page <= 1;
  nextPage.disabled = payload.page >= payload.total_pages;
  listResults.innerHTML = '';

  if (!payload.items.length) {
    emptyState.hidden = false;
    return;
  }
  emptyState.hidden = true;

  for (const item of payload.items) {
    const card = document.createElement('article');
    card.className = 'decisionCard';
    card.dataset.decisionId = item.decision_id;
    card.innerHTML = `
      <div class="decisionHeader">
        <div>
          <button class="decisionButton" type="button">${item.decision_id}</button>
          <div class="pill">${item.governance_posture}</div>
        </div>
        <div class="meta">${new Date(item.created_timestamp).toLocaleString()}</div>
      </div>
      <div class="decisionMeta">
        <div><strong>Family</strong><br>${formatValue(item.recommended_family)}</div>
        <div><strong>State</strong><br>${item.decision_state}</div>
        <div><strong>Ruleset</strong><br>${item.ruleset_version}</div>
        <div><strong>Review</strong><br>${item.review_required ? 'required' : 'not required'}</div>
      </div>
      <div class="decisionActions">
        <a href="/audit/${item.decision_id}" target="_blank" rel="noreferrer">Open Record</a>
        <a href="/audit/${item.decision_id}/export?download=true" target="_blank" rel="noreferrer">JSON</a>
        <a href="/audit/${item.decision_id}/export?format=pdf&download=true" target="_blank" rel="noreferrer">PDF</a>
      </div>
    `;
    card.querySelector('.decisionButton').addEventListener('click', () => loadDetail(item.decision_id));
    listResults.appendChild(card);
  }
  highlightSelected();
}

function highlightSelected() {
  for (const card of listResults.querySelectorAll('.decisionCard')) {
    card.classList.toggle('is-selected', card.dataset.decisionId === selectedDecisionId);
  }
}

async function loadDetail(decisionId) {
  selectedDecisionId = decisionId;
  highlightSelected();

  if (!decisionId) {
    detailPlaceholder.hidden = false;
    detailContent.hidden = true;
    detailActions.hidden = true;
    detailSubtitle.textContent = 'Select a decision from the audit list to inspect context, outcome, rules, and exports.';
    return;
  }

  const response = await fetch(`/audit/${decisionId}`);
  const record = await response.json();

  detailPlaceholder.hidden = true;
  detailContent.hidden = false;
  detailActions.hidden = false;
  detailSubtitle.textContent = `${record.audit_metadata.decision_type} · ${record.audit_metadata.audit_record_id}`;
  viewJsonLink.href = `/audit/${decisionId}`;
  downloadPdfLink.href = `/audit/${decisionId}/export?format=pdf&download=true`;

  renderRequestSummary(record);
  renderContext(record);
  renderOutcome(record);
  renderTrace(record);
}

function renderRequestSummary(record) {
  requestSummary.innerHTML = '';
  requestSummary.append(
    createKeyValueCard('Raw User Request', record.request_snapshot.raw_user_request),
    createKeyValueCard('Interaction Mode', record.request_snapshot.interaction_mode),
    createKeyValueCard('Session ID', record.audit_metadata.session_id),
    createKeyValueCard('Questions Asked', record.request_snapshot.questions_asked),
  );
}

function renderContext(record) {
  const context = record.normalized_context_snapshot;
  normalizedContext.innerHTML = '';
  normalizedContext.append(
    createKeyValueCard('Facility Context', [context.facility_context.facility_type, context.facility_context.lifecycle_phase]),
    createKeyValueCard('System Context', [context.system_context.system_name, context.system_context.subsystem_name, context.system_context.system_function]),
    createKeyValueCard('Service Context', [context.service_context.service_function, context.service_context.duty_profile, context.service_context.required_flow_behavior]),
    createKeyValueCard('Process Context', [
      `fluid=${context.process_context.fluid_class}`,
      `raw=${context.process_context.fluid_description_raw}`,
      `viscosity_cp=${context.process_context.viscosity_cp}`,
      `temperature_c=${context.process_context.temperature_c}`,
    ]),
    createKeyValueCard('Nuclear Constraint Context', [
      context.nuclear_constraint_context.safety_class,
      context.nuclear_constraint_context.leakage_tolerance,
      context.nuclear_constraint_context.radiation_environment,
      context.nuclear_constraint_context.seismic_or_eq_requirement,
    ]),
  );
}

function renderOutcome(record) {
  const outcome = record.decision_outcome;
  decisionOutcome.innerHTML = '';
  decisionOutcome.append(
    createKeyValueCard('Recommended Family', outcome.recommended_family),
    createKeyValueCard('Alternative Families', outcome.alternative_families_considered),
    createKeyValueCard('Governance Posture', outcome.governance_posture),
    createKeyValueCard('Review Required', record.review_lifecycle.review_required ? 'yes' : 'no'),
    createKeyValueCard('Assumptions', outcome.assumptions),
    createKeyValueCard('Warnings', outcome.warnings),
    createKeyValueCard('Selection Basis', outcome.selection_basis),
    createKeyValueCard('Next Action', outcome.next_action),
  );
}

function renderTrace(record) {
  const layerTitles = {
    design_basis: 'Design Basis Layer',
    standards_compliance: 'Standards Layer',
    equipment_decision: 'Equipment Decision Layer',
    qualification_review: 'Qualification Layer',
  };
  ruleDrilldown.innerHTML = '';

  for (const layerTrace of record.layer_execution_trace) {
    const triggered = record.rule_execution_trace
      .filter((trace) => trace.rule_layer === layerTrace.layer_name && trace.triggered);
    const section = document.createElement('section');
    section.className = 'traceLayer';
    section.innerHTML = `
      <h4>${layerTitles[layerTrace.layer_name] || layerTrace.layer_name}</h4>
      <div class="traceSummary">
        <div class="traceStat"><strong>Rules Evaluated</strong><span>${layerTrace.rules_evaluated_count}</span></div>
        <div class="traceStat"><strong>Rules Triggered</strong><span>${layerTrace.rules_triggered_count}</span></div>
      </div>
      <p><strong>Layer Effects:</strong> ${formatValue(layerTrace.governance_effect)}</p>
      <p><strong>Outputs:</strong> ${formatValue(layerTrace.layer_output_summary)}</p>
      <div class="ruleCards">
        ${triggered.length ? triggered.map(renderTriggeredRuleCard).join('') : '<div class="ruleCard"><div class="ruleCardBody"><p>none</p></div></div>'}
      </div>
    `;
    ruleDrilldown.appendChild(section);
  }
}

function renderTriggeredRuleCard(trace) {
  return `
    <details class="ruleCard">
      <summary>
        <div class="ruleMeta">
          <strong>${trace.rule_id}</strong>
          <span>${trace.rule_name}</span>
        </div>
        <div class="pill">${trace.rule_type}</div>
      </summary>
      <div class="ruleCardBody">
        <div>
          <h5>Condition Summary</h5>
          <ul>${renderListItems(trace.condition_summary)}</ul>
        </div>
        <div>
          <h5>Action Summary</h5>
          <ul>${renderListItems(trace.action_summary)}</ul>
        </div>
        <div>
          <h5>Trace Note</h5>
          <p>${formatValue(trace.trace_text)}</p>
        </div>
      </div>
    </details>
  `;
}

function renderListItems(items) {
  if (!items || !items.length) {
    return '<li>none</li>';
  }
  return items.map((item) => `<li>${item}</li>`).join('');
}

filtersForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  await loadPage(1);
});

prevPage.addEventListener('click', async () => {
  if (currentPage > 1) {
    await loadPage(currentPage - 1);
  }
});

nextPage.addEventListener('click', async () => {
  if (currentPage < totalPages) {
    await loadPage(currentPage + 1);
  }
});

loadPage(1);