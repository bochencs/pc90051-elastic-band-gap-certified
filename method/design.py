import argparse
import json
import shutil
from fractions import Fraction
from math import isqrt
from pathlib import Path


def moduli(instance):
    phases = []
    for row in instance['materials']:
        young, nu, density = [Fraction(row[key]) for key in ('young_GPa','poisson','density_kg_m3')]
        phases.append((young/(2*(1+nu)),young/(3*(1-2*nu)),density))
    shear, _, density = phases[0]
    return [(mu/shear,bulk/shear,rho/density) for mu,bulk,rho in phases]


def root(number, upward):
    scale = 10**8
    floor = isqrt(int(number*scale**2))
    return Fraction(floor+int(upward and floor**2 < number*scale**2),scale)


def choose(target, assets):
    if target[0] == target[1]:
        return assets/'identical', None
    best = Fraction(1)
    choice = None
    for anchor in json.loads((assets/'anchors.json').read_text()):
        reference = moduli(anchor)
        ratios = [[new/old for new,old in zip(row,base)] for row,base in zip(target,reference)]
        elastic = [value for row in ratios for value in row[:2]]
        density = [row[2] for row in ratios]
        lower = Fraction(anchor['interval'][0])*root(max(elastic)/min(density),True)
        upper = Fraction(anchor['interval'][1])*root(min(elastic)/max(density),False)
        if upper/lower > best:
            best = upper/lower
            choice = assets/anchor['asset'], (lower,upper)
    return choice


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--instance',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    target = moduli(json.loads(args.instance.read_text()))
    selection = choose(target,Path(__file__).parent/'assets')
    args.output.mkdir(parents=True,exist_ok=True)
    if not selection:
        (args.output/'outcome.json').write_text('{"status":"no-certified-gap"}\n')
        return
    source, interval = selection
    shutil.copyfile(source/'structure.json',args.output/'structure.json')
    certificate = source/'certificate.json'
    output = args.output/'certificate.json'
    data = json.loads(certificate.read_text())
    if interval and interval != tuple(Fraction(data[key]) for key in ('omega_lower','omega_upper')):
        data['omega_lower'], data['omega_upper'] = map(str,interval)
        data['free_cr']['shear'] = str(min(row[0] for row in target))
        output.write_text(json.dumps(data,separators=(',',':'))+'\n')
    else:
        shutil.copyfile(certificate,output)


if __name__ == '__main__':
    main()
