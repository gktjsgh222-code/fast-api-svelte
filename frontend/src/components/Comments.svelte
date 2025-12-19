<script>
    import fastapi from "../lib/api";
    import Error from "./Error.svelte";
    import { username } from "../lib/store";
    import moment from "moment/min/moment-with-locales";
    moment.locale("ko");

    export let answer_id;

    let comments = [];
    let content = "";
    let loading = true;
    let submitting = false;
    let error = { detail: [] };

    function get_comment() {
        let url = "/api/comment/" + answer_id
        let params = {}

        fastapi("get", url, params, (json) => {
            loading = false;
            comments = json;
        }, (json_error) => {
            error = json_error
        })
    }

    function post_comment(event) {
        event.preventDefault()

        let url = "/api/comment/create/" + answer_id
        let params = {
            content : content
        }

        fastapi('post', url, params,
            (json) => {
                content = ''
                error = {detail:[]}
                get_comment()
            },
            (err_json) => {
                error = err_json
            }
        )
    }

    get_comment()
</script>

{#if loading}
    <div class="text-muted small">댓글 불러오는 중...</div>
{:else}
    <Error {error} />
    {#if $username}
        <div class="comment-form mb-3 ms-3">
            <textarea class="form-control from-control-sm" rows="2" placeholder="댓글을 입력하세요." bind:value={content}></textarea>
            <div class="d-flex justify-content-end mt-2">
                <input type="submit" value="등록" class="btn btn-sm btn-primary" disabled={submitting} on:click={post_comment} />
            </div>
            <div class="small text-muted mb-2">💬 댓글 {comments.length}</div>
        </div>
    {:else}
        <div class="text-muted small mv-3 ms-3">댓글을 작성하려면 로그인하세요.</div>    
    {/if}    
    <ul class="list-group list-group-flush mt-2 comment-list">
        {#each comments as comment}
            <li class="list-group-item px-0 py-2 border-0">
                <div class="comment-item d-flex">
                    <div class="comment-arrow">↳</div>
                    <div class="comment-body">
                        <div class="comment-header">
                            <span class="comment-user">{comment.user.username}</span>
                            <span class="comment-date">{moment(comment.create_date).format("YYYY년 MM월 DD일 a hh:mm",)}</span>
                        </div>
                        <div class="comment-content">
                            {comment.content}
                        </div>
                    </div>
                </div>
            </li>
        {/each}
    </ul>
{/if}
