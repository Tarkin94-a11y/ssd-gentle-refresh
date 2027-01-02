function help12(){return '<h3>'+t('help.wizard_14_0')+'</h3><p>'+t('help.last_scan_opens_saved_summary_run_fresh')+'</p><h3>'+t('help.reading_results')+'</h3><p>'+t('help.select_refresh_heatmap_before_after_show_slow')+'</p><p>'+t('help.recovered_meets_avg_where_required_p5_improved')+'</p>'+'<h3>16.2.2 · '+t('help.calibration_verification')+'</h3><p>'+t('help.wizard_samples_7_12_large_files_before')+'</p>'+'<h3>Windows · 16.2.2</h3><p>'+t('help.system_volume_pro_offers_sfc_dism_without')+'</p>'+'<div style="white-space:pre-wrap">'+xe(t('help.ssd_gentle_refresh_14_0_user_guide'))+'</div>'}
function xhelp(){
 return [['safe','v4 System Safe',t('help.now_directly_main_refresh_method_dropdown_as')],...xfields(),...xplans(),['','Scan → Refresh',t('help.back_up_first_save_settings_turn_off')],
 ['','Score · 0–100',t('help.higher_scores_mean_more_slowdown_uses_avg')],
 ['','NTFS',t('help.map_shows_logical_clusters_at_scan_time')],
 ['','MB/s · I/O',t('help.approximate_limit_between_blocks_zero_disables_counters')]].map(([k,t,d])=>'<h3>'+t+'</h3>'+d).join('')
}
