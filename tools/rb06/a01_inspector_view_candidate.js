/* RB06 #102 candidate: read-only external inspector, no network or game actions.
 * RB11 supplies the authenticated, server-verified payload and visible revision.
 * Keep the mount outside the 410×502 play surface. No art or runtime changes.
 */
(() => {
  'use strict';
  const labels = {
    wisdom: 'Sabiduría / conocimiento', bonds: 'Vínculos / memoria', legacy: 'Legado / crónica',
    personality: 'Personalidad', gift_mastery: 'Maestría del don', weapon_mastery: 'Dominio del arma',
    techniques: 'Técnicas del Raider', guide: 'Poderes del Guía'
  };
  const verbs = {ask_private:'Conversar en privado',examine_seal:'Examinar el sello',observe:'Observar',
    mediate:'Mediar',guard_closed:'Conservar la carta cerrada',close:'Cerrar aventura'};
  const words = {letters_maela_testimony:'Cartas de otros inviernos',letters_lintel_seen:'Sello y dintel coinciden',
    letters_consent:'Mediación consentida',letters_guarded:'Custodia de la carta',A01_seen:'Aventura cerrada',
    table_for_two:'Una mesa para dos',closed_envelope:'El sobre cerrado'};
  const format = value => Array.isArray(value) ? (value.join(' · ') || 'Sin registro local') : (value ?? 'Sin registro local');
  const add = (parent, tag, value, cls) => {
    const node = parent.ownerDocument.createElement(tag);
    if (cls) node.className = cls;
    if (value !== undefined) node.textContent = String(value);
    parent.append(node);
    return node;
  };
  function render(mount, payload, expectedRevision) {
    if (!mount || mount.closest('.a01-device,.a20-device,.battle-screen')) throw Error('Inspector must be outside the Watch surface');
    const open = mount.querySelector('details')?.open || false;
    mount.replaceChildren();
    const panel = add(mount,'details',undefined,'rb06-inspector'); panel.open = open;
    add(panel,'summary','Evaluación de la interacción');
    add(panel,'p','Laboratorio local · no modifica campaña','rb06-scope');
    const valid = payload?.status === 'verified' && payload.namespace === 'a01' &&
      payload.scope === 'local_lab_only' && payload.campaign_write === false &&
      Number.isInteger(expectedRevision) && expectedRevision >= 0 && payload.revision === expectedRevision &&
      Array.isArray(payload.events) && payload.events.length === expectedRevision &&
      payload.events.every((event,index)=>event.receipt_valid===true && event.revision===index+1) &&
      payload.summary && payload.dimensions && Object.keys(labels).every(key=>payload.dimensions[key]);
    if (!valid) {
      add(panel,'p','No verificable. Actualiza la lectura de la partida antes de evaluar resultados.','rb06-unconfirmed');
      return panel;
    }
    add(panel,'p',`Revisión confirmada ${payload.revision}`,'rb06-revision');
    const counts = add(panel,'div',undefined,'rb06-counts');
    for (const [label,value] of [['Conocimientos',payload.summary.knowledge.length],['Recuerdos',payload.summary.memory?1:0],['Crónica',payload.summary.chronicle.length]]) {
      const item=add(counts,'div',undefined,'rb06-count');add(item,'strong',value);add(item,'span',label);
    }
    const dimensions = add(panel,'div',undefined,'rb06-dimensions');
    for (const [key,label] of Object.entries(labels)) {
      const dim=payload.dimensions[key], row=add(dimensions,'div',undefined,'rb06-dimension');
      add(row,'h3',label);
      if (dim.evaluation==='not_evaluated') add(row,'p','No evaluado');
      else if (dim.evaluation==='qualitative_evidence_only') {
        add(row,'p',`Antes: ${format(dim.before)}`);add(row,'p',`Después: ${format(dim.after)}`);
      } else add(row,'p','No verificable');
    }
    add(panel,'h3','Historial confirmado');
    if (!payload.events.length) add(panel,'p','Aún no hay interacciones guardadas.');
    const history = add(panel,'ol',undefined,'rb06-events');
    for (const event of payload.events) {
      const row = add(history,'li');
      add(row,'strong',`R${event.revision} · ${verbs[event.requested_action] || 'Acción registrada'}`);
      if (event.pending) add(row,'p','Pendiente: sin desenlace confirmado.');
      else if (event.actual_raider_action) add(row,'p',`Acción real: ${verbs[event.actual_raider_action] || 'Confirmada'}`);
      const changes = [...(event.delta?.facts || []), ...(event.delta?.memory ? [event.delta.memory] : []), ...(event.delta?.chronicle || [])];
      const named = [...new Set(changes.map(key=>words[key]).filter(Boolean))];
      add(row,'p',named.length ? named.join(' · ') : 'Sin cambio de progresión local');
      add(row,'small','Recibo y cadena verificados');
    }
    return panel;
  }
  window.NexusA01InspectorCandidate = {render};
})();
