<?php
declare(strict_types=1);
require_once __DIR__ . '/releases.php';
function ah_render_guides(?array $release): void
{
    $label = $release === null ? 'Development guides' : 'AmiHASS ' . $release['version'] . ' guides';
    ?><section id="release-guides" class="section wrap" aria-labelledby="release-guides-title"><div class="section-top"><p class="eyebrow">FOR YOUR VERSION</p></div><h2 id="release-guides-title"><?= ah_html($label) ?></h2><p>Instructions match <?= $release === null ? 'the development branch' : 'the published release' ?>.</p><div class="actions"><?php foreach (['docs/USAGE.md' => 'Usage guide', 'REQUIREMENTS.txt' => 'Requirements', 'SDK' => 'SDK', 'CHANGELOG.MD' => 'Changes'] as $path => $title): ?><a class="text-link" href="<?= ah_html(ah_guide_url($release, $path)) ?>"><?= ah_html($title) ?> ↗</a><?php endforeach; ?></div><details class="setup-details"><summary>Known issues and limits</summary><ul><?php foreach (ah_guide_issues($release) as $issue): ?><li><?= ah_html($issue) ?></li><?php endforeach; ?></ul><?php if ($release !== null): ?><p><a href="<?= ah_html($release['url']) ?>">Release notes ↗</a></p><?php endif; ?></details></section><?php
}
