import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from issues.models import CriticalIssue, Issue, LowPriorityIssue, Reporter
from issues.storage import load_issues, load_reporters, save_issues, save_reporters


def _parse_body(request):
    try:
        return json.loads(request.body.decode('utf-8') or '{}')
    except json.JSONDecodeError:
        return None


@csrf_exempt
@require_http_methods(['GET', 'POST'])
def reporters_view(request):
    if request.method == 'POST':
        data = _parse_body(request)
        if data is None:
            return JsonResponse({'error': 'Invalid JSON body'}, status=400)

        reporters = load_reporters()
        reporter_id = data.get('id')
        if reporter_id is not None and any(r['id'] == reporter_id for r in reporters):
            return JsonResponse({'error': 'Reporter with this id already exists'}, status=400)

        reporter = Reporter(
            id=data.get('id'),
            name=data.get('name', ''),
            email=data.get('email', ''),
            team=data.get('team', ''),
        )
        try:
            reporter.validate()
        except ValueError as exc:
            return JsonResponse({'error': str(exc)}, status=400)

        record = reporter.to_dict()
        reporters.append(record)
        save_reporters(reporters)
        return JsonResponse(record, status=201)

    reporters = load_reporters()
    reporter_id = request.GET.get('id')
    if reporter_id is not None:
        try:
            reporter_id = int(reporter_id)
        except ValueError:
            return JsonResponse({'error': 'id must be an integer'}, status=400)
        for reporter in reporters:
            if reporter['id'] == reporter_id:
                return JsonResponse(reporter, status=200)
        return JsonResponse({'error': 'Reporter not found'}, status=404)

    return JsonResponse(reporters, safe=False, status=200)


@csrf_exempt
@require_http_methods(['GET', 'POST'])
def issues_view(request):
    if request.method == 'POST':
        data = _parse_body(request)
        if data is None:
            return JsonResponse({'error': 'Invalid JSON body'}, status=400)

        issues = load_issues()
        issue_id = data.get('id')
        if issue_id is not None and any(i['id'] == issue_id for i in issues):
            return JsonResponse({'error': 'Issue with this id already exists'}, status=400)

        priority = data.get('priority', '')
        common = {
            'id': data.get('id'),
            'title': data.get('title', ''),
            'description': data.get('description', ''),
            'status': data.get('status', ''),
            'priority': priority,
            'reporter_id': data.get('reporter_id'),
        }

        if priority == 'critical':
            issue = CriticalIssue(**common)
        elif priority == 'low':
            issue = LowPriorityIssue(**common)
        else:
            issue = Issue(**common)

        try:
            issue.validate()
        except ValueError as exc:
            return JsonResponse({'error': str(exc)}, status=400)

        response_data = issue.to_dict()
        response_data['message'] = issue.describe()

        issues.append(issue.to_dict())
        save_issues(issues)
        return JsonResponse(response_data, status=201)

    issues = load_issues()

    issue_id = request.GET.get('id')
    if issue_id is not None:
        try:
            issue_id = int(issue_id)
        except ValueError:
            return JsonResponse({'error': 'id must be an integer'}, status=400)
        for issue in issues:
            if issue['id'] == issue_id:
                return JsonResponse(issue, status=200)
        return JsonResponse({'error': 'Issue not found'}, status=404)

    status_filter = request.GET.get('status')
    if status_filter is not None:
        filtered = [issue for issue in issues if issue.get('status') == status_filter]
        return JsonResponse(filtered, safe=False, status=200)

    return JsonResponse(issues, safe=False, status=200)
