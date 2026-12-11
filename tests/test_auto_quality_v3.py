"""Regression cases captured from the 2026-12-10 instructor lecture output."""
from lecture_slide_generator.slide_quality import tidy_points
from lecture_slide_generator.sequencing_v08 import order_slides_v08


def test_saas_definition_is_not_repeated():
    points = [
        'SaaS delivers fully functional applications over the internet, typically via a web browser on a subscription basis.',
        'The provider manages all hardware, operating systems, networking, and data storage.',
        'Software as a Service (SaaS) delivers fully functional applications over the internet on a subscription basis, eliminating the need to install or maintain anything locally.',
    ]
    cleaned = tidy_points(points)
    assert len(cleaned) == 2
    assert any('SaaS' in p for p in cleaned)
    assert any('provider manages' in p for p in cleaned)


def test_iaas_provider_restatement_is_removed():
    points = [
        'Amazon Web Services (AWS) EC2 & EBS offer scalable virtual servers and block storage volumes.',
        'Microsoft Azure Virtual Machines provide enterprise-grade virtual infrastructure.',
        'Google Cloud Platform (GCP) Compute Engine features high-performance, customizable virtual machines.',
        'Examples of IaaS include: Hyperscaler Public Clouds Amazon Web Services (AWS) EC2 & EBS: The industry pioneer offering scalable virtual servers (Elastic Compute Cloud) and block storage volumes (Elastic Block Store).',
    ]
    assert len(tidy_points(points)) == 3


def test_vpc_and_cidr_duplicate_definitions_removed():
    points = [
        'VPC is a private virtual network dedicated to your cloud account.',
        'CIDR is a method for allocating IP addresses and routing internet protocol packets.',
        'VPC & Networking Fundamentals * VPC (Virtual Private Cloud): An isolated, private virtual network dedicated to your cloud account, allowing you to run resources in a secure, defined network environment.',
        'CIDR (Classless Inter-Domain Routing): A method for allocating IP addresses and routing internet protocol packets (e.g., 10.0.0.0/16), defining the total IP address pool for your VPC.',
    ]
    cleaned = tidy_points(points)
    assert len(cleaned) == 2
    assert any(p.startswith('VPC') for p in cleaned)
    assert any(p.startswith('CIDR') for p in cleaned)


def test_distinct_storage_types_are_not_removed():
    points = [
        'Object storage supports static assets, backups, and data lakes.',
        'Block storage supports databases and virtual machine boot volumes.',
        'File storage supports shared file systems and lift-and-shift applications.',
    ]
    assert tidy_points(points) == points


def test_foundations_before_saas_in_llm_sequencing():
    title = {'title': 'Introduction to Cloud Computing', 'points': [], 'sources': []}
    names = ['Evolution of Computing', 'Definition of SaaS',
             'Characteristics of the Capital Expenditure Era',
             'IaaS Examples', 'IAM Policy Example', 'Cost Optimization Case Study']
    slides = [title] + [{'title': n, 'points': [n], 'sources': [{'page': i}]}
                        for i, n in enumerate(names, 1)]
    def fake_model(_prompt):
        return {'stages': {n: 'core_concepts' for n in names},
                'order': list(names), 'prerequisites': {}}
    ordered = order_slides_v08(slides, caller=fake_model)
    result = [s['title'] for s in ordered[1:]]
    assert result.index('Characteristics of the Capital Expenditure Era') < result.index('Definition of SaaS')
    assert result.index('Evolution of Computing') < result.index('IaaS Examples')
    assert result[-1] == 'Cost Optimization Case Study'
    assert len(result) == len(names)
    assert sum(bool(s.get('sources')) for s in ordered[1:]) == len(names)
