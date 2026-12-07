import runpy

def run(context):
    module=runpy.run_path('/Users/balubabu/projects/hardware/CoryDora/V2/mechanical/fusion/reassemble_smoke.py')
    module['run'](context)
