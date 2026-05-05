/**
 * Unit tests for Int64Pair sentinel round-trip logic used in TabGroupComponent.
 *
 * These tests directly exercise the regular expressions that preserve Int64 precision
 * during JSON import/export without mounting the full Angular component.
 */

// Sentinel helper functions mirroring the logic in tab-group.component.ts
function applyImportSentinels(raw: string): string {
  return raw
    .replace(/Infinity/g, '"%Infinity%"')
    .replace(/("m_(?:low|high)"\s*:\s*)(-?\d+)/g, '$1"$2"');
}

function applyExportSentinels(serialized: string): string {
  return serialized
    .replace(/"%Infinity%"/g, 'Infinity')
    .replace(/("m_(?:low|high)"\s*:\s*)"(-?\d+)"/g, '$1$2');
}

describe('Int64Pair sentinel', () => {
  it('preserves large positive int64 precision through round-trip', () => {
    const raw = '{"characterCustomizationNew":{"body":{"m_low":8049113716129456219,"m_high":6141556048863175771}}}';

    // Import: raw text → quoted strings → JSON.parse
    const transformed = applyImportSentinels(raw);
    const obj = JSON.parse(transformed);

    expect(obj.characterCustomizationNew.body.m_low).toBe('8049113716129456219');
    expect(obj.characterCustomizationNew.body.m_high).toBe('6141556048863175771');

    // Export: JSON.stringify → restore numeric strings to bare integers
    const exported = applyExportSentinels(JSON.stringify(obj));

    expect(exported).toContain('"m_low":8049113716129456219');
    expect(exported).toContain('"m_high":6141556048863175771');
  });

  it('preserves large negative int64 precision through round-trip', () => {
    const raw = '{"characterCustomizationNew":{"hair":{"m_low":-2759370373151601841,"m_high":783895456165690602}}}';

    const transformed = applyImportSentinels(raw);
    const obj = JSON.parse(transformed);

    expect(obj.characterCustomizationNew.hair.m_low).toBe('-2759370373151601841');
    expect(obj.characterCustomizationNew.hair.m_high).toBe('783895456165690602');

    const exported = applyExportSentinels(JSON.stringify(obj));

    expect(exported).toContain('"m_low":-2759370373151601841');
    expect(exported).toContain('"m_high":783895456165690602');
  });

  it('Infinity sentinel still works after import', () => {
    const raw = '{"conditionsList":[{"Duration":Infinity,"Timer":-1.0}]}';

    const transformed = applyImportSentinels(raw);
    const obj = JSON.parse(transformed);

    expect(obj.conditionsList[0].Duration).toBe('%Infinity%');
  });

  it('Infinity sentinel still works after export', () => {
    const obj = { conditionsList: [{ Duration: '%Infinity%', Timer: -1.0 }] };
    const exported = applyExportSentinels(JSON.stringify(obj));

    expect(exported).toContain('"Duration":Infinity');
  });

  it('Infinity and Int64 sentinels coexist without interference', () => {
    const raw = '{"conditionsList":[{"Duration":Infinity,"Timer":-1.0}],"characterCustomizationNew":{"body":{"m_low":8049113716129456219,"m_high":6141556048863175771}}}';

    const transformed = applyImportSentinels(raw);
    const obj = JSON.parse(transformed);

    // Infinity sentinel
    expect(obj.conditionsList[0].Duration).toBe('%Infinity%');

    // Int64 sentinel
    expect(obj.characterCustomizationNew.body.m_low).toBe('8049113716129456219');
    expect(obj.characterCustomizationNew.body.m_high).toBe('6141556048863175771');

    // Export restores both
    const exported = applyExportSentinels(JSON.stringify(obj));

    expect(exported).toContain('"Duration":Infinity');
    expect(exported).toContain('"m_low":8049113716129456219');
    expect(exported).toContain('"m_high":6141556048863175771');
  });

  it('does not corrupt small integer values that are not m_low/m_high', () => {
    const raw = '{"version":14,"role":7,"characterCustomizationNew":{"role":7,"body":{"m_low":12345,"m_high":67890}}}';

    const transformed = applyImportSentinels(raw);
    const obj = JSON.parse(transformed);

    // Non-m_low/m_high integers remain as numbers
    expect(obj.version).toBe(14);
    expect(obj.role).toBe(7);
    expect(obj.characterCustomizationNew.role).toBe(7);

    // m_low/m_high become strings
    expect(obj.characterCustomizationNew.body.m_low).toBe('12345');
    expect(obj.characterCustomizationNew.body.m_high).toBe('67890');
  });
});
