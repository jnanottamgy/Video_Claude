/* "Why Singapore" reel: THE RING, the gold circle every scene hands to the next.
 *
 * Handoff state (the first and last frame of every scene from 8.233 to 28.800, and S8's first frame):
 *   a thin gold ring, centre (540, 880), radius 300, 4 px, with a soft glow. Nothing inside it.
 * Scenes add a thick data gauge (16 px, same radius) on top when they need one, and remove it before the handoff.
 *
 *   whyRing.markup({id})             -> <svg> for the whole stage (1080x1920) with:
 *        #<id>-thin    the handoff ring (circle)                   #<id>-track  the gauge's faint track (opacity 0)
 *        #<id>-glow    a blurred copy of the gauge (opacity 0)     #<id>-arc    the gauge (0..1 via setGauge)
 *   whyRing.setGauge(id, p)          -> sets the gauge (and its glow) to a fraction p of the circle, from 12 o'clock clockwise
 *   whyRing.C, CX, CY, R, CIRC       -> geometry
 * The gauge's ends are round. p is clamped to [0, 1]; p = 0 hides the gauge completely. */
(function (g) {
  var CX = 540, CY = 880, R = 300, CIRC = 2 * Math.PI * R;
  function markup(o) {
    o = o || {}; var id = o.id || "ring";
    return '<svg class="why-ring" id="' + id + '" viewBox="0 0 1080 1920" width="1080" height="1920" ' +
      'style="position:absolute;left:0;top:0;overflow:visible;pointer-events:none" xmlns="http://www.w3.org/2000/svg">' +
      '<defs>' +
      '<linearGradient id="' + id + '-gold" x1="0" y1="' + (CY - R) + '" x2="0" y2="' + (CY + R) + '" gradientUnits="userSpaceOnUse">' +
      '<stop offset="0" stop-color="#fbefc8"/><stop offset="0.38" stop-color="#e8cb86"/><stop offset="0.62" stop-color="#c9a35a"/>' +
      '<stop offset="1" stop-color="#9c7a35"/></linearGradient>' +
      '<filter id="' + id + '-blur" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="11"/></filter>' +
      '<filter id="' + id + '-soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="5"/></filter>' +
      '</defs>' +
      '<circle id="' + id + '-thinglow" cx="' + CX + '" cy="' + CY + '" r="' + R + '" fill="none" stroke="rgba(232,196,120,0.55)" stroke-width="10" filter="url(#' + id + '-soft)"/>' +
      '<circle id="' + id + '-thin" cx="' + CX + '" cy="' + CY + '" r="' + R + '" fill="none" stroke="url(#' + id + '-gold)" stroke-width="4"/>' +
      '<circle id="' + id + '-track" cx="' + CX + '" cy="' + CY + '" r="' + R + '" fill="none" stroke="rgba(244,239,227,0.10)" stroke-width="16" opacity="0"/>' +
      '<circle id="' + id + '-glow" cx="' + CX + '" cy="' + CY + '" r="' + R + '" fill="none" stroke="rgba(232,196,120,0.75)" stroke-width="26" ' +
      'stroke-linecap="round" filter="url(#' + id + '-blur)" transform="rotate(-90 ' + CX + ' ' + CY + ')" ' +
      'stroke-dasharray="' + CIRC.toFixed(3) + ' ' + CIRC.toFixed(3) + '" stroke-dashoffset="' + CIRC.toFixed(3) + '" opacity="0"/>' +
      '<circle id="' + id + '-arc" cx="' + CX + '" cy="' + CY + '" r="' + R + '" fill="none" stroke="url(#' + id + '-gold)" stroke-width="16" ' +
      'stroke-linecap="round" transform="rotate(-90 ' + CX + ' ' + CY + ')" ' +
      'stroke-dasharray="' + CIRC.toFixed(3) + ' ' + CIRC.toFixed(3) + '" stroke-dashoffset="' + CIRC.toFixed(3) + '" opacity="0"/>' +
      '</svg>';
  }
  function setGauge(id, p) {
    p = Math.max(0, Math.min(1, p));
    var off = (CIRC * (1 - p)).toFixed(3), vis = p > 0.0005 ? 1 : 0;
    var a = document.getElementById(id + "-arc"), gl = document.getElementById(id + "-glow");
    if (a) { a.setAttribute("stroke-dashoffset", off); a.setAttribute("opacity", vis); }
    if (gl) { gl.setAttribute("stroke-dashoffset", off); gl.setAttribute("opacity", vis * 0.9); }
  }
  g.whyRing = { markup: markup, setGauge: setGauge, CX: CX, CY: CY, R: R, CIRC: CIRC };
})(window);
