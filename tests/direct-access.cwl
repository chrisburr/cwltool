#!/usr/bin/env cwl-runner
cwlVersion: v1.2
class: CommandLineTool
$namespaces:
  cwltool: "http://commonwl.org/cwltool#"
requirements:
  cwltool:DirectAccessRequirement: {}
inputs:
  src: File
baseCommand: echo
arguments: [$(inputs.src.location)]
stdout: out.txt
outputs:
  loc:
    type: stdout
