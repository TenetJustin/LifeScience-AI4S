function nameKey(value) {
 return value.normalize('NFKC').trim().replace(/\s+/g,' ').toLowerCase();
}
function showHistory(query) {
 const {entries, previous_version, candidate_version, commit} = data.history;
 const matches = query ? entries.filter(row => row.track === state.track && nameKey(row.label) === query) : [];
 $('history').hidden = !matches.length;
 $('history-status').textContent = matches.length ? `${previous_version} 名称。${candidate_version} 路径仅供候选审查。` : '';
 const source = 'https://github.com/TenetJustin/LifeScience-AI4S/blob/' + commit + '/';
 const rows = matches.map(row => {
   const li = element('li');
   const labels = element('strong','',`${row.node} ${row.label}`);
   const candidates = element('p','',`候选去向 ${row.targets.join('、')}`);
   const nameLink = element('a','',`旧名原字段 ${row.name_reference.pointer}`);
   nameLink.href = source + row.name_reference.path;
   const migrationLink = element('a','',`迁移原字段 ${row.migration_reference.pointer}`);
   migrationLink.href = source + row.migration_reference.path;
   li.dataset.historyNode = row.node;
   li.append(labels,candidates,nameLink,document.createTextNode(' · '),migrationLink);
   return li;
 });
 $('history-results').replaceChildren(...rows);
}
