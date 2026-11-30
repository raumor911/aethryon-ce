"""Frozen operational vocabulary 1.0.0. No prompts or network adapters."""
PHASE_ROLES={
 'construction':('planning','procurement','site_preparation','civil_works','inspection','handover'),
 'modular':('design','prefabrication','logistics','site_assembly','commissioning'),
 'business':('validation','setup','launch','operations'),
 'it':('build','deploy','verify')}
REQUIRED_ROLES={
 'construction':{'civil_works','inspection','handover'},
 'modular':{'prefabrication','logistics','site_assembly','commissioning'},
 'business':{'validation','setup','launch','operations'},
 'it':{'build','deploy','verify'}}

def action(roles,inputs,output,capability):
    return {'roles':roles,'input_kinds':tuple(inputs),'output_kind':output,'capability':capability}

ACTIONS={
 'engineering.design':action({'construction':('planning',),'modular':('design',)},('requirements',),'design','engineering_design'),
 'resource.procure':action({'construction':('procurement',),'modular':('prefabrication',),
                           'business':('setup',),'it':('build',)},('design','requirements','service_configuration'),'procurement_record','procurement'),
 'construction.prepare_site':action({'construction':('site_preparation',)},('design',),'site_ready','site_operations'),
 'construction.execute':action({'construction':('civil_works',)},('site_ready','design'),'constructed_asset','civil_works'),
 'construction.inspect':action({'construction':('inspection','handover')},('constructed_asset','acceptance_record'),'acceptance_record','technical_inspection'),
 'modular.prefabricate':action({'modular':('prefabrication',)},('design',),'module_batch','prefabrication'),
 'modular.transport':action({'modular':('logistics',)},('module_batch',),'delivered_modules','physical_logistics'),
 'modular.assemble':action({'modular':('site_assembly',)},('delivered_modules',),'assembled_asset','site_assembly'),
 'modular.commission':action({'modular':('commissioning',)},('assembled_asset',),'acceptance_record','technical_inspection'),
 'business.validate':action({'business':('validation',)},('business_brief',),'validation_record','business_validation'),
 'business.setup':action({'business':('setup',)},('validation_record',),'service_configuration','business_setup'),
 'business.launch':action({'business':('launch',)},('service_configuration','verification_report'),'launch_record','business_launch'),
 'business.operate':action({'business':('operations',)},('launch_record',),'operations_record','recurring_operations'),
 'digital.build':action({'it':('build',),'business':('setup',)},('source',),'release_artifact','digital_build'),
 'digital.deploy':action({'it':('deploy',),'business':('launch',)},('release_artifact',),'deployment','digital_deployment'),
 'digital.verify':action({'it':('verify',),'business':('launch',)},('deployment',),'verification_report','digital_verification')}
