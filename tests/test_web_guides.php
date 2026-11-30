<?php
declare(strict_types=1);
require __DIR__ . '/../public-web/inc/release_guides.php';
function guide_check(bool $ok): void { if (!$ok) throw new RuntimeException('Guide assertion failed'); }
$r = ['tag'=>'0.3','version'=>'0.3','url'=>'https://github.com/retrocs-org/amihass/releases/tag/0.3'];
guide_check(str_contains(ah_guide_url($r,'docs/USAGE.md'), '/blob/0.3/docs/USAGE.md'));
guide_check(str_contains(ah_guide_url(null,'SDK'), '/tree/main/SDK'));
guide_check(count(ah_guide_issues($r)) === 3);
guide_check(count(ah_guide_issues(['tag'=>'0.4','version'=>'0.4'])) === 2);
foreach ([['tag'=>'../main'],['tag'=>'<script>']] as $bad) { try { ah_guide_url($bad,'SDK'); throw new RuntimeException('Invalid tag accepted'); } catch (InvalidArgumentException $e) {} }
try { ah_guide_url($r,'../../secret'); throw new RuntimeException('Invalid path accepted'); } catch (InvalidArgumentException $e) {}
ob_start(); ah_render_guides($r); $html=ob_get_clean(); guide_check(str_contains($html,'AmiHASS 0.3 guides') && !str_contains($html,'/main/'));
ob_start(); ah_render_guides(null); $html=ob_get_clean(); guide_check(str_contains($html,'Development guides') && str_contains($html,'Release information is unavailable'));
echo "Release guides: tagged links, known issues, no-release state and invalid paths/tags passed.\n";

ob_start(); ah_render_download_guides($r); $html=ob_get_clean();
guide_check(str_contains($html, '/blob/0.3/docs/USAGE.md') && str_contains($html, '/blob/0.3/REQUIREMENTS.txt') && str_contains($html, 'Known issues and limits for 0.3') && str_contains($html, 'Health may not open'));
$old = ['tag'=>'v0.2','version'=>'0.2','url'=>'https://github.com/retrocs-org/amihass/releases/tag/v0.2','published_at'=>1,'assets'=>[]];
ob_start(); ah_render_downloads(['latest'=>$r+['published_at'=>1,'assets'=>[]],'older'=>[$old],'status'=>'ok']); $html=ob_get_clean();
guide_check(str_contains($html,'/blob/0.3/docs/USAGE.md') && str_contains($html,'/blob/v0.2/docs/USAGE.md') && str_contains($html,'Known issues and limits for 0.2') && !str_contains($html,'/main/'));
echo "Download guides: latest and earlier releases retain their own exact tags and known issues.\n";
