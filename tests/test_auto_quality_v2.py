"""No-model regression tests for source-text cleanup and pedagogical order."""
from lecture_slide_generator.slide_quality import tidy_points
from lecture_slide_generator.sequencing_v08 import order_slides_v08


def test_redundant_iaas_fragment_removed():
    points = [
        'IaaS provides core services like compute, block & object storage, virtual networking, and load balancers.',
        'Operational tasks include provisioning, OS patching, scaling, and backups.',
        'IaaS – Details - Core services: Compute (VMs, containers), Block & Object storage, Virtual networking, Load balancers.',
    ]
    assert tidy_points(points) == points[:2]


def test_heading_fragment_removed():
    points = [
        'Organizations rely primarily on cloud infrastructure, SaaS, and pay-as-you-go models.',
        'IT spending shifts from capital investment to flexible monthly operational expenses.',
        'Phase 3: Operational Expenditure (OpEx) Era (2020–2026) — What it is: The modern cloud-first paradigm.',
    ]
    assert tidy_points(points) == points[:2]


def test_storage_bullets_remain_distinct():
    points = [
        'Object storage services like S3, Blob, and Cloud Storage are used for static assets, backups, and data lakes.',
        'Block storage services such as EBS, Managed Disks, and Persistent Disk are used for VM boot volumes and databases.',
        'File storage services like EFS, Azure Files, and Filestore are used for shared file systems and lift-and-shift applications.',
        'Archive storage services like Glacier, Azure Archive, and Nearline are used for long-term compliance storage.',
    ]
    assert tidy_points(points) == points


def test_foundations_before_implementation_no_llm():
    names = [
        'Storage Services Overview', 'Evolution of Computing',
        'IaaS Details', 'Characteristics of the Operational Expenditure Era',
        'Comparison of SaaS with IaaS and PaaS', 'IAM Policy Example',
        'Cost Optimization Case Study',
    ]
    slides = [{'title': 'Introduction to Cloud Computing', 'points': [], 'sources': []}] + [
        {'title': title, 'points': [title], 'sources': []} for title in names]
    ordered = order_slides_v08(slides, caller=None)
    titles = [slide['title'] for slide in ordered[1:]]
    assert titles.index('Evolution of Computing') < titles.index('IaaS Details')
    assert titles.index('Comparison of SaaS with IaaS and PaaS') < titles.index('Storage Services Overview')
    assert titles.index('IaaS Details') < titles.index('Storage Services Overview')
    assert titles.index('Storage Services Overview') < titles.index('IAM Policy Example')
    assert titles[-1] == 'Cost Optimization Case Study'
    assert len(titles) == len(names)
